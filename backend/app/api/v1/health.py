from fastapi import APIRouter, Depends
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.database import get_db

router = APIRouter(tags=["Health"])


@router.get("/health")
def health_check(db: Session = Depends(get_db)) -> dict:
    """Report whether the API is running and the database is reachable."""
    try:
        db.execute(text("SELECT 1"))
        database_status = "ok"
    except SQLAlchemyError:
        database_status = "unreachable"

    return {
        "status": "ok" if database_status == "ok" else "degraded",
        "app": settings.app_name,
        "environment": settings.environment,
        "database": database_status,
    }