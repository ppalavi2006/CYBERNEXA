from contextlib import asynccontextmanager

from fastapi import FastAPI

from backend.config import settings
from backend.api.routes import router
from backend.services import lora_engine


@asynccontextmanager
async def lifespan(app):
    lora_engine.load()
    yield


app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="Indian Consumer Rights and Cyber-Safety Assistant",
    lifespan=lifespan,
)

app.include_router(router)


@app.get("/")
def root():
    return {
        "message": f"Welcome to {settings.APP_NAME}",
        "status": "running",
    }