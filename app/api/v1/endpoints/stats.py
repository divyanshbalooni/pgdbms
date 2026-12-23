from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.database import get_db

router = APIRouter()


class PortalStats(BaseModel):
    pgs: int
    students: int
    pg_staff: int
    guardians: int


@router.get("/overview", response_model=PortalStats)
def get_portal_stats(db: Session = Depends(get_db)):
    try:
        counts = db.execute(
            text(
                """
                SELECT
                    (SELECT COUNT(*) FROM pg) AS pgs,
                    (SELECT COUNT(*) FROM student) AS students,
                    (SELECT COUNT(*) FROM pg_staff) AS pg_staff,
                    (SELECT COUNT(DISTINCT g_pid) FROM guardian) AS guardians
                """
            )
        ).mappings().one()
    except SQLAlchemyError as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Portal statistics are unavailable because the database could not be queried.",
        ) from exc

    return PortalStats(**counts)
