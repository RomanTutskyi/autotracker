
from fastapi import FastAPI

from app.config import settings


app = FastAPI(
    title=settings.app_name,
    description=(
        "REST API for vehicle maintenance, fuel consumption, "
        "mileage and expense tracking."
    ),
    version=settings.app_version,
    debug=settings.debug,
)


@app.get("/", tags=["System"])
def root():
    return {
        "name": settings.app_name,
        "message": "Welcome to AutoTracker!",
        "status": "running",
    }
