import os
from fastapi import FastAPI

from app.core.config import UPLOAD_DIR, RESULT_DIR
from app.api.upload import router as upload_router
from app.api.jobs import router as jobs_router
from app.api.results import router as results_router

app = FastAPI(title="Distributed Sequence Inference")

os.makedirs(UPLOAD_DIR, exist_ok=True)
os.makedirs(RESULT_DIR, exist_ok=True)

app.include_router(upload_router)
app.include_router(jobs_router)
app.include_router(results_router)


@app.get("/")
def root():
    return {"message": "Distributed Sequence Inference API is running"}


@app.get("/health")
def health():
    return {"status": "ok"}