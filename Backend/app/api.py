from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from .config import settings
from .database import get_session

router = APIRouter()


@router.get("/")
def root():
    return {"service": settings.app_name, "status": "running"}


@router.get("/health")
def health_check():
    return {"status": "ok"}


@router.get("/health/ready")
def readiness(session: Session = Depends(get_session)):
    try:
        version = session.scalar(text("SELECT postgis_lib_version()"))
    except SQLAlchemyError:
        version = None

    if not version:
        raise HTTPException(status_code=503, detail="Service unavailable")
    return {"status": "ready", "database": "ok", "postgis": "ok"}
