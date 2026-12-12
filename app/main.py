
from fastapi import FastAPI


app = FastAPI(
    title="AutoTracker API",
    description=(
        "REST API for vehicle maintenance, fuel consumption, "
        "mileage and expense tracking."
    ),
    version="0.1.0",
)


@app.get("/", tags=["System"])
def root():
    return {
        "name": "AutoTracker API",
        "message": "Welcome to AutoTracker!",
        "status": "running",
    }
