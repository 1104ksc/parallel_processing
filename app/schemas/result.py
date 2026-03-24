from pydantic import BaseModel


class TaskResultItem(BaseModel):
    task_id: int
    sequence_name: str
    status: str
    prediction: str | None = None
    score: float | None = None
    error_message: str | None = None


class JobResultsResponse(BaseModel):
    job_id: int
    filename: str
    total_tasks: int
    completed_tasks: int
    failed_tasks: int
    results: list[TaskResultItem]