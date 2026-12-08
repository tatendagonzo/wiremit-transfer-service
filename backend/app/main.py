"""Wiremit Transfer Service REST API."""

from fastapi import Depends, FastAPI, HTTPException
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.database import get_db


app = FastAPI(
    title="Wiremit Transfer Service",
    description="REST API for managing demonstration USD transfers.",
    version="1.0.0",
)


@app.get("/health")
def health_check(db: Session = Depends(get_db)):
    """Check whether the API and database are available."""

    try:
        db.execute(text("SELECT 1"))
    except SQLAlchemyError:
        raise HTTPException(
            status_code=503,
            detail="Database is unavailable",
        )

    return {"status": "ok"}