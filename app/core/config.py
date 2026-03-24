import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

UPLOAD_DIR = os.path.join(BASE_DIR, "data", "uploads")
RESULT_DIR = os.path.join(BASE_DIR, "data", "results")

DATABASE_URL = "postgresql://localhost/seq_inference_db"
REDIS_URL = "redis://localhost:6379/0"