from fastapi import FastAPI

from backend.config import settings
from backend.api.routes import router


app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="Indian Consumer Rights and Cyber-Safety Assistant"
)

app.include_router(router)


@app.get("/")
def root():
    return {
        "message": f"Welcome to {settings.APP_NAME}",
        "status": "running"
    }