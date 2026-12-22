from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.routers import tasks, projects, users, comments, auth
from app.core.redis import redis_client
from app.db.session import engine


@asynccontextmanager
async def lifespan(app: FastAPI):
    yield

    await redis_client.aclose()
    await engine.dispose()


app = FastAPI(lifespan=lifespan)

app.include_router(tasks.router)
app.include_router(projects.router)
app.include_router(users.router)
app.include_router(comments.router)
app.include_router(auth.router)