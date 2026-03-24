# Distributed Biological Sequence Inference System

FastAPI, Redis, Celery, PostgreSQL을 활용하여
**biological sequence batch inference를 위한 비동기 분산 처리 시스템**을 구현한 프로젝트입니다.

단일 요청 처리 수준을 넘어,
**대량 sequence를 병렬로 처리하고 성능 향상을 정량적으로 검증**하는 것을 목표로 합니다.

---

# Overview

이 프로젝트는 biological sequence(FASTA)를 입력으로 받아
각 sequence를 개별 task로 분할한 뒤,
Celery worker를 통해 병렬로 inference를 수행하는 시스템입니다.

### 전체 흐름

```
FASTA Upload
    ↓
Sequence Parsing
    ↓
Task 분할 (N개)
    ↓
Redis Queue
    ↓
Celery Workers (병렬 처리)
    ↓
Result 저장 (PostgreSQL)
    ↓
CSV Export / API 조회
```

---

# Key Features

* FASTA 기반 batch inference 처리
* Redis 기반 task queue
* Celery worker 병렬 처리
* PostgreSQL 기반 안정적인 상태 관리
* Job / Task / Result 구조 설계
* CSV 결과 자동 생성
* Benchmark 기반 성능 검증

---

# Architecture

### Tech Stack

| Layer           | Technology         |
| --------------- | ------------------ |
| API             | FastAPI            |
| Queue           | Redis              |
| Worker          | Celery             |
| Database        | PostgreSQL         |
| ORM             | SQLAlchemy         |
| Data Processing | Biopython / Pandas |

---

# Project Structure

```
app/
├── core/
│   ├── config.py
│   ├── database.py
│   └── celery_app.py
├── models/
│   ├── job.py
│   ├── task.py
│   └── result.py
├── services/
│   ├── predictor.py
│   ├── result_service.py
│   └── model_loader.py
├── workers/
│   └── inference_tasks.py
├── routers/
│   └── job_router.py
└── main.py

benchmark.py
requirements.txt
```

---

# Installation

## 1. Python 환경

```bash
pip install -r requirements.txt
```

## 2. Redis 실행

```bash
redis-server
```

## 3. PostgreSQL 실행

```bash
brew services start postgresql@16
createdb seq_inference_db
```

---

# Configuration

## `app/core/config.py`

```python
DATABASE_URL = "postgresql://localhost/seq_inference_db"
REDIS_URL = "redis://localhost:6379/0"
```

---

# Run

## 1. DB 초기화

```bash
python -m app.core.init_db
```

## 2. FastAPI 실행

```bash
uvicorn app.main:app --reload
```

## 3. Celery Worker 실행

```bash
celery -A app.core.celery_app.celery_app worker \
--loglevel=info \
--concurrency=4 \
--pool=prefork
```

---

# API Endpoints

## Upload FASTA

```http
POST /jobs/upload
```

## Job 상태 조회

```http
GET /jobs/{job_id}
```

## 결과 조회

```http
GET /jobs/{job_id}/results
```

## CSV 다운로드

```http
GET /jobs/{job_id}/download
```

---

# Benchmark

42개 sequence task (task당 약 2초) 기준

| Concurrency | Time      | Speedup |
| ----------- | --------- | ------- |
| 1           | 85.02 sec | 1.00x   |
| 2           | 44.27 sec | 1.92x   |
| 4           | 23.71 sec | 3.59x   |

### 결과 분석

* worker 수 증가에 따라 처리 시간이 선형적으로 감소
* queue 기반 병렬 처리 구조의 효과 검증
* 시스템 오버헤드 존재하지만 높은 scaling 효율 확보

---

# Troubleshooting & Lessons Learned

## 1. SQLite 병목 문제

초기 구현에서는 SQLite를 사용했으나
다중 worker 환경에서 write contention 발생

→ 해결: PostgreSQL로 전환

---

## 2. Race Condition (Lost Update)

```python
job.completed_tasks += 1
```

위 방식은 병렬 환경에서 값 유실 발생

→ 해결: atomic update 적용

```python
update(Job).values(
    completed_tasks=Job.completed_tasks + 1
)
```

---

## 3. Connection Pool 문제

Celery prefork 환경에서 connection 공유 문제 발생

→ 해결:

```python
poolclass=NullPool
```

---

## 4. Worker Prefetch 문제

worker가 task를 과도하게 선점하는 문제 발생

→ 해결:

```python
worker_prefetch_multiplier = 1
task_acks_late = True
```

---

# Key Takeaways

* 단순 inference가 아닌 **운영 가능한 AI 시스템 설계**
* 비동기 처리와 병렬 처리의 실제 구현 경험
* 데이터베이스 선택이 시스템 안정성에 미치는 영향 이해
* race condition 및 concurrency 문제 해결 경험
* 성능을 benchmark로 정량적으로 검증

---

# Future Work

* 실제 biological sequence model 연결
* Kubernetes 기반 scaling
* distributed worker (multi-node)
* monitoring (Prometheus / Grafana)
* API rate limiting

---

# Summary

이 프로젝트는 단순한 AI 모델 구현을 넘어
**대량 inference를 처리할 수 있는 시스템을 설계하고,
병렬 처리 성능을 실험적으로 검증한 프로젝트**입니다.

---


