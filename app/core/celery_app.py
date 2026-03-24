from celery import Celery
from app.core.config import REDIS_URL

celery_app = Celery(
    "distributed_seq_inference",
    broker=REDIS_URL,
    backend=REDIS_URL,
    include=["app.workers.inference_tasks"]
)

celery_app.conf.task_track_started = True
celery_app.conf.result_expires = 3600
celery_app.conf.task_serializer = "json"
celery_app.conf.accept_content = ["json"]
celery_app.conf.result_serializer = "json"
celery_app.conf.timezone = "Asia/Seoul"
celery_app.conf.enable_utc = True

celery_app.conf.worker_prefetch_multiplier = 1
celery_app.conf.task_acks_late = True