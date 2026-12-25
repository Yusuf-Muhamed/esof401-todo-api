import json, logging
from fastapi import HTTPException

class JsonFormatter(logging.Formatter):
    def format(self, record):
        return json.dumps({"level": record.levelname, "message": record.getMessage(), "student": "Youssef Mohamed"})

handler = logging.StreamHandler()
handler.setFormatter(JsonFormatter())
log = logging.getLogger("todo")
log.addHandler(handler)
log.setLevel(logging.INFO)

from fastapi import FastAPI

app = FastAPI(title="To-Do API - Youssef Mohamed - 20232022087")

@app.get("/health")
def health():
    return {"status": "ok"}
tasks = []

@app.get("/tasks")
def list_tasks():
    return tasks

@app.post("/tasks")
def add_task(title: str):
    if not title.strip():
        log.error("Empty task title")
        raise HTTPException(400, "Title is required")
    log.info("Adding a task")
    task = {"id": len(tasks) + 1, "title": title}
    tasks.append(task)
    return task

@app.get("/tasks/{task_id}")
def get_task(task_id: int):
    for task in tasks:
        if task["id"] == task_id:
            return task
    log.warning(f"Task {task_id} not found")
    raise HTTPException(404, "Task not found")