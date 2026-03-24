import os
import pandas as pd
from sqlalchemy.orm import Session

from app.core.config import RESULT_DIR
from app.models.job import Job
from app.models.task import Task
from app.models.result import Result


def get_job_results(db: Session, job_id: int):
    rows = (
        db.query(Task, Result)
        .outerjoin(Result, Task.id == Result.task_id)
        .filter(Task.job_id == job_id)
        .all()
    )

    results = []
    for task, result in rows:
        results.append({
            "task_id": task.id,
            "sequence_name": task.sequence_name,
            "status": task.status,
            "prediction": result.prediction if result else None,
            "score": result.score if result else None,
            "error_message": task.error_message
        })

    return results


def save_job_results_to_csv(db: Session, job_id: int) -> str | None:
    job = db.query(Job).filter(Job.id == job_id).first()
    if job is None:
        return None

    rows = get_job_results(db, job_id)
    if len(rows) == 0:
        return None

    output_path = os.path.join(RESULT_DIR, f"job_{job_id}_results.csv")
    df = pd.DataFrame(rows)
    df.to_csv(output_path, index=False)

    return output_path