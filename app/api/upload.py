import os
import shutil

from fastapi import APIRouter, UploadFile, File, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.config import UPLOAD_DIR
from app.core.database import get_db
from app.schemas.job import JobCreateResponse
from app.services.fasta_parser import parse_fasta
from app.services.job_service import create_job, create_tasks_for_job, update_job_total_tasks
from app.workers.inference_tasks import process_sequence_task

router = APIRouter(prefix="/jobs", tags=["Upload"])


@router.post("/upload", response_model=JobCreateResponse)
def upload_fasta(file: UploadFile = File(...), db: Session = Depends(get_db)):
    if not file.filename.endswith((".fasta", ".fa", ".faa")):
        raise HTTPException(status_code=400, detail="Only FASTA files are allowed.")

    save_path = os.path.join(UPLOAD_DIR, file.filename)

    with open(save_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    sequences = parse_fasta(save_path)
    if len(sequences) == 0:
        raise HTTPException(status_code=400, detail="No sequences found in FASTA file.")

    job = create_job(db, filename=file.filename)
    tasks = create_tasks_for_job(db, job_id=job.id, sequences=sequences)
    job = update_job_total_tasks(db, job, total_tasks=len(tasks))

    for task in tasks:
        process_sequence_task.delay(task.id)

    return JobCreateResponse(
        job_id=job.id,
        status=job.status,
        total_tasks=job.total_tasks
    )