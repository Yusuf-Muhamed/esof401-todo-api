import json
import logging
import time
from typing import Dict, List

from fastapi import FastAPI, HTTPException
from fastapi.responses import Response
from prometheus_client import Counter, Histogram, generate_latest, CONTENT_TYPE_LATEST
from pydantic import BaseModel, Field

# Structured JSON application logs
class JsonFormatter(logging.Formatter):
    def format(self, record):
        return json.dumps({
            "level": record.levelname,
            "message": record.getMessage(),
            "student": "Youssef Mohamed",
            "student_id": "20232022087",
            "logger": record.name,
        })

handler = logging.StreamHandler()
handler.setFormatter(JsonFormatter())
logger = logging.getLogger("todo_api")
logger.handlers.clear()
logger.addHandler(handler)
logger.setLevel(logging.INFO)
logger.propagate = False

REQUESTS = Counter(
    "todo_http_requests_total",
    "Total HTTP requests",
    ["method", "endpoint", "status"],
)
REQUEST_DURATION = Histogram(
    "todo_http_request_duration_seconds",
    "HTTP request duration in seconds",
    ["method", "endpoint"],
)

app = FastAPI(
    title="To-Do API - Youssef Mohamed - 20232022087",
    version="1.0.0",
    description="A small API with health checks and Prometheus metrics.",
)

class TaskCreate(BaseModel):
    title: str = Field(min_length=1, max_length=200)

tasks: List[Dict] = []

@app.middleware("http")
async def observe_requests(request, call_next):
    start = time.perf_counter()
    status_code = 500
    try:
        response = await call_next(request)
        status_code = response.status_code
        return response
    finally:
        elapsed = time.perf_counter() - start
        path = request.url.path
        # Avoid high-cardinality task IDs in metric labels.
        endpoint = "/tasks/{task_id}" if path.startswith("/tasks/") else path
        REQUESTS.labels(request.method, endpoint, str(status_code)).inc()
        REQUEST_DURATION.labels(request.method, endpoint).observe(elapsed)
        logger.info(
            f"{request.method} {endpoint} completed with status {status_code} "
            f"in {elapsed:.4f}s"
        )

@app.get("/health")
def health():
    return {"status": "ok"}

@app.get("/metrics", include_in_schema=False)
def metrics():
    return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)

@app.get("/tasks")
def list_tasks():
    logger.info("Tasks list requested")
    return tasks

@app.post("/tasks", status_code=201)
def add_task(task_data: TaskCreate):
    title = task_data.title.strip()
    if not title:
        logger.error("Rejected task with empty title")
        raise HTTPException(status_code=400, detail="Title is required")
    task = {"id": len(tasks) + 1, "title": title}
    tasks.append(task)
    logger.info(f"Created task {task['id']}")
    return task

@app.get("/tasks/{task_id}")
def get_task(task_id: int):
    for task in tasks:
        if task["id"] == task_id:
            return task
    logger.warning(f"Task {task_id} not found")
    raise HTTPException(status_code=404, detail="Task not found")
