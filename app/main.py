from fastapi import FastAPI

from app.routers import tasks, projects, users, comments, auth

app = FastAPI()

app.include_router(tasks.router)
app.include_router(projects.router)
app.include_router(users.router)
app.include_router(comments.router)
app.include_router(auth.router)

