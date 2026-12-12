
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.config import settings
from app.database import get_db
from app.services.version import get_git_commit


router = APIRouter(
    tags=["System"],
)


@router.get("/version")
def get_version():
    git_commit = get_git_commit()

    return {
        "application": settings.app_name,
        "version": settings.app_version,
        "git_commit": git_commit,
        "git_commit_short": git_commit[:7]
        if git_commit != "unknown"
        else "unknown",
    }


@router.get(
    "/health",
    responses={
        503: {"description": "Database unavailable"}
    },
)
def health_check(
    db: Session = Depends(get_db),
):
    try:
        db.execute(text("SELECT 1"))

    except SQLAlchemyError as exc:
        raise HTTPException(
            status_code=503,
            detail="Database is unavailable",
        ) from exc

    return {
        "status": "healthy",
        "application": settings.app_name,
        "database": "connected",
    }
