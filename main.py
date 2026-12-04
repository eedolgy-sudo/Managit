import uvicorn
from typing import Annotated
from fastapi import Depends, FastAPI, HTTPException
from schemas import TaskCreate, TaskRead, User #, Notification
from pathlib import Path
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from fastapi.security import OAuth2PasswordBearer
from database import (db_delete_task, db_select_tasks, db_select_task,
                      db_add_data, db_update_task)
from database import TaskDB, UserDB

app = FastAPI()

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")

global_temp_list = []

FRONTEND = Path(__file__).resolve().parent / "frontend"

app.mount(
    "/static",
    StaticFiles(directory=FRONTEND),
    name="static"
)


@app.get("/")
async def home():
    return FileResponse(FRONTEND / "index.html")


@app.get("/tasks", response_model=list[TaskRead])
async def get_tasks(token: Annotated[str, Depends(oauth2_scheme)]):
    return db_select_tasks()


@app.get("/tasks/{task_id}")
async def get_task(task_id: int, token: Annotated[str, Depends(oauth2_scheme)]):
    task = db_select_task(task_id)

    if task is None:
        raise HTTPException(status_code=404, detail="Task not found")

    return task


@app.post("/tasks")
async def create_task(task: TaskCreate, token: Annotated[str, Depends(oauth2_scheme)]):
    new_task = TaskDB(**task.model_dump())
    db_add_data([new_task])
    return 'Task ' + task.name + ' created successfully'


@app.patch("/tasks/{task_id}")
def update_task(task_id: int, task: TaskCreate, token: Annotated[str, Depends(oauth2_scheme)]):
    changes = task.model_dump(exclude_unset=True)
    updated = update_task(user_id, task_id, changes)

    if not updated:
        raise HTTPException(status_code=404, detail="Task not found")

    return {"message": "Task updated successfully"}


@app.delete("/tasks/{task_id}")
def delete_task(task_id: int, token: Annotated[str, Depends(oauth2_scheme)]):
    deleted = delete_task(user_id, task_id)

    if not deleted:
        raise HTTPException(status_code=404, detail="Task not found")

    return {"message": "Task deleted successfully"}


if __name__ == "__main__":
    uvicorn.run("main:app", reload=True)