import os
from datetime import datetime, timezone
from sqlalchemy import update

from app.core.celery_app import celery_app
from app.core.database import SessionLocal
from app.models.task import Task
from app.models.job import Job
from app.models.result import Result
from app.services.result_service import save_job_results_to_csv
from app.services.predictor import predict_sequence


@celery_app.task(name="process_sequence_task")
def process_sequence_task(task_id: int):
    db = SessionLocal()
    print(f"[START] pid={os.getpid()} task_id={task_id}")

    try:
        task = db.query(Task).filter(Task.id == task_id).first()
        if task is None:
            return {"error": f"Task {task_id} not found"}

        if task.status == "success":
            return {"message": f"Task {task_id} already processed"}

        existing_result = db.query(Result).filter(Result.task_id == task.id).first()
        if existing_result:
            return {
                "task_id": task.id,
                "prediction": existing_result.prediction,
                "score": existing_result.score,
                "message": "Result already exists"
            }

        task.status = "processing"
        task.started_at = datetime.now(timezone.utc)
        db.commit()

        result_dict = predict_sequence(task.sequence_text)
        prediction = str(result_dict["prediction"])
        score = float(result_dict["score"])

        result = Result(
            task_id=task.id,
            prediction=prediction,
            score=score
        )
        db.add(result)

        task.status = "success"
        task.finished_at = datetime.now(timezone.utc)
        db.commit()

        db.execute(
            update(Job)
            .where(Job.id == task.job_id)
            .values(
                completed_tasks=Job.completed_tasks + 1,
                status="processing"
            )
        )
        db.commit()

        job = db.query(Job).filter(Job.id == task.job_id).first()
        is_done = (job.completed_tasks + job.failed_tasks == job.total_tasks)

        if is_done:
            job.status = "completed"
            job.finished_at = datetime.now(timezone.utc)
            db.commit()
            save_job_results_to_csv(db, job.id)

        print(f"[END] pid={os.getpid()} task_id={task_id}")

        return {
            "task_id": task.id,
            "prediction": prediction,
            "score": score
        }

    except Exception as e:
        db.rollback()
        print(f"[ERROR] pid={os.getpid()} task_id={task_id} error={e}")

        failed_task = db.query(Task).filter(Task.id == task_id).first()
        if failed_task:
            failed_task.status = "failed"
            failed_task.error_message = str(e)
            failed_task.finished_at = datetime.now(timezone.utc)
            db.commit()

            db.execute(
                update(Job)
                .where(Job.id == failed_task.job_id)
                .values(
                    failed_tasks=Job.failed_tasks + 1,
                    status="processing"
                )
            )
            db.commit()

            job = db.query(Job).filter(Job.id == failed_task.job_id).first()
            is_done = (job.completed_tasks + job.failed_tasks == job.total_tasks)

            if is_done:
                job.status = "completed"
                job.finished_at = datetime.now(timezone.utc)
                db.commit()
                save_job_results_to_csv(db, job.id)

        return {"error": str(e)}

    finally:
        db.close()