import os
from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.job import Job
from app.schemas.result import JobResultsResponse
from app.services.result_service import get_job_results, save_job_results_to_csv

router = APIRouter(prefix="/jobs", tags=["Results"])


@router.get("/{job_id}/results", response_model=JobResultsResponse)
def read_job_results(job_id: int, db: Session = Depends(get_db)):
    job = db.query(Job).filter(Job.id == job_id).first()
    if job is None:
        raise HTTPException(status_code=404, detail="Job not found")

    results = get_job_results(db, job_id)

    return JobResultsResponse(
        job_id=job.id,
        filename=job.filename,
        total_tasks=job.total_tasks,
        completed_tasks=job.completed_tasks,
        failed_tasks=job.failed_tasks,
        results=results
    )


@router.get("/{job_id}/download")
def download_job_results(job_id: int, db: Session = Depends(get_db)):
    job = db.query(Job).filter(Job.id == job_id).first()
    if job is None:
        raise HTTPException(status_code=404, detail="Job not found")

    csv_path = save_job_results_to_csv(db, job_id)
    if csv_path is None or not os.path.exists(csv_path):
        raise HTTPException(status_code=404, detail="Result file not found")

    return FileResponse(
        path=csv_path,
        filename=os.path.basename(csv_path),
        media_type="text/csv"
    )