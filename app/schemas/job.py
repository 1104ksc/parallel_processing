from pydantic import BaseModel
from typing import Optional


class JobCreateResponse(BaseModel):
    job_id: int
    status: str
    total_tasks: int


class JobStatusResponse(BaseModel):
    job_id: int
    filename: str
    status: str
    total_tasks: int
    completed_tasks: int
    failed_tasks: int
    progress: float