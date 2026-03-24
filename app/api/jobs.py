from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.job import Job
from app.models.task import Task
from app.schemas.job import JobStatusResponse

router = APIRouter(prefix="/jobs", tags=["Jobs"])


@router.get("/{job_id}", response_model=JobStatusResponse)
def get_job_status(job_id: int, db: Session = Depends(get_db)):
    job = db.query(Job).filter(Job.id == job_id).first()

    if job is None:
        raise HTTPException(status_code=404, detail="Job not found")

    progress = 0.0
    if job.total_tasks > 0:
        progress = round(((job.completed_tasks + job.failed_tasks) / job.total_tasks) * 100, 2)

    return JobStatusResponse(
        job_id=job.id,
        filename=job.filename,
        status=job.status,
        total_tasks=job.total_tasks,
        completed_tasks=job.completed_tasks,
        failed_tasks=job.failed_tasks,
        progress=progress
    )


@router.get("/{job_id}/tasks")
def get_job_tasks(job_id: int, db: Session = Depends(get_db)):
    job = db.query(Job).filter(Job.id == job_id).first()
    if job is None:
        raise HTTPException(status_code=404, detail="Job not found")

    tasks = db.query(Task).filter(Task.job_id == job_id).all()

    return {
        "job_id": job.id,
        "filename": job.filename,
        "tasks": [
            {
                "task_id": task.id,
                "sequence_name": task.sequence_name,
                "status": task.status,
                "retry_count": task.retry_count,
                "error_message": task.error_message
            }
            for task in tasks
        ]
    }