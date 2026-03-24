from app.core.database import Base, engine

# 모델 import 반드시 필요
from app.models.job import Job
from app.models.task import Task
from app.models.result import Result


def init_db():
    Base.metadata.create_all(bind=engine)


if __name__ == "__main__":
    init_db()
    print("Database tables created successfully.")