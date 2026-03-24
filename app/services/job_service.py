from sqlalchemy.orm import Session
from app.models.job import Job
from app.models.task import Task


def create_job(db: Session, filename: str) -> Job:
    job = Job(
        filename=filename,
        status="uploaded",
        total_tasks=0,
        completed_tasks=0,
        failed_tasks=0
    )
    db.add(job)
    db.commit()
    db.refresh(job)
    return job


def create_tasks_for_job(db: Session, job_id: int, sequences: list[dict]) -> list[Task]:
    tasks = []

    for seq in sequences:
        task = Task(
            job_id=job_id,
            sequence_name=seq["sequence_name"],
            sequence_text=seq["sequence_text"],
            status="queued"
        )
        db.add(task)
        tasks.append(task)

    db.commit()

    for task in tasks:
        db.refresh(task)

    return tasks


def update_job_total_tasks(db: Session, job: Job, total_tasks: int):
    job.total_tasks = total_tasks
    job.status = "queued"
    db.commit()
    db.refresh(job)
    return job