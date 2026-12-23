from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, ConfigDict
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.student import Student

router = APIRouter(tags=["student"])


class StudentCreate(BaseModel):
    pid: int
    sid: str
    university: str
    pgid: int
    room_number: int


class StudentResponse(StudentCreate):
    model_config = ConfigDict(from_attributes=True)


@router.post("/new", response_model=StudentResponse, status_code=status.HTTP_201_CREATED)
def new_student(payload: StudentCreate, db: Session = Depends(get_db)):
    student_row = Student(**payload.model_dump())
    db.add(student_row)
    try:
        db.commit()
        db.refresh(student_row)
    except SQLAlchemyError as exc:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc.orig) if exc.orig else "Database error",
        )
    return student_row