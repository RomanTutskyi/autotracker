
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import Depends, FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from app import models
from app.config import settings
from app.database import Base, engine
from app.middleware.request_logging import RequestLoggingMiddleware
from app.routers import (
    cars,
    fuel,
    maintenance,
    statistics,
    reminders,
    currency,
    system,
)
from app.security import verify_api_key


STATIC_DIR = Path(__file__).resolve().parent / "static"


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    yield
    engine.dispose()


app = FastAPI(
    title=settings.app_name,
    description=(
        "REST API for vehicle maintenance, fuel consumption, "
        "mileage and expense tracking."
    ),
    version=settings.app_version,
    debug=settings.debug,
    lifespan=lifespan,
)


app.add_middleware(RequestLoggingMiddleware)


app.mount(
    "/static",
    StaticFiles(directory=STATIC_DIR),
    name="static",
)


app.include_router(cars.router)
app.include_router(fuel.router)
app.include_router(maintenance.router)
app.include_router(statistics.router)
app.include_router(reminders.router)
app.include_router(currency.router)
app.include_router(system.router)


@app.get("/", tags=["System"])
def root():
    return {
        "name": settings.app_name,
        "message": "Welcome to AutoTracker!",
        "status": "running",
    }


@app.get("/dashboard", include_in_schema=False)
def dashboard():
    return FileResponse(STATIC_DIR / "index.html")


@app.get(
    "/auth/check",
    tags=["Authentication"],
    dependencies=[Depends(verify_api_key)],
)
def check_authentication():
    return {
        "authenticated": True,
        "message": "API key is valid",
    }
