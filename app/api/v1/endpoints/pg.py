import hashlib
import hmac
from datetime import date

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, ConfigDict, SecretStr
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.pg import PG
from app.models.room import Room

router = APIRouter(tags=["pg"])


class PGCreate(BaseModel):
    pgid: int
    address_first_line: str
    address_second_line: str
    pincode: int
    license_number: str
    fire_noc_number: str
    structural_audit_number: str
    number_of_cctv: int
    number_of_exits: int
    number_of_floors: int
    construction_date: date


class PGResponse(PGCreate):
    model_config = ConfigDict(from_attributes=True)


class PGInfoResponse(PGCreate):
    state: str


class PGLoginRequest(BaseModel):
    license_number: str
    password: SecretStr


class PGLoginResponse(BaseModel):
    authenticated: bool


class RoomCreate(BaseModel):
    pgid: int
    room_number: int
    bathrooms: int
    capacity: int
    floor_number: int
    carpet_area: int
    base_rent: int


class RoomResponse(RoomCreate):
    model_config = ConfigDict(from_attributes=True)


class RoomStatusResponse(RoomResponse):
    occupancy: int


@router.post("/new", response_model=PGResponse, status_code=status.HTTP_201_CREATED)
def new_pg(payload: PGCreate, db: Session = Depends(get_db)):
    pg_row = PG(**payload.model_dump())
    db.add(pg_row)
    try:
        db.commit()
        db.refresh(pg_row)
    except SQLAlchemyError as exc:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc.orig) if exc.orig else "Database error",
        )
    return pg_row


@router.get("/getpginfo", response_model=PGInfoResponse)
def get_pg_info(license_number: str, db: Session = Depends(get_db)):
    try:
        pg_info = db.execute(
            text(
                """
                SELECT
                    pg.pgid,
                    pg.address_first_line,
                    pg.address_second_line,
                    pg.pincode,
                    pincode_location.state,
                    pg.license_number,
                    pg.fire_noc_number,
                    pg.structural_audit_number,
                    pg.number_of_cctv,
                    pg.number_of_exits,
                    pg.number_of_floors,
                    pg.construction_date
                FROM pg
                JOIN pincode_location ON pincode_location.pincode = pg.pincode
                WHERE pg.license_number = :license_number
                """
            ),
            {"license_number": license_number.strip()},
        ).mappings().one_or_none()
    except SQLAlchemyError as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="PG information is temporarily unavailable.",
        ) from exc

    if pg_info is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="PG not found.",
        )

    return PGInfoResponse(**pg_info)


@router.post("/login", response_model=PGLoginResponse)
def login_pg(payload: PGLoginRequest, db: Session = Depends(get_db)):
    submitted_hash = hashlib.sha256(
        payload.password.get_secret_value().encode("utf-8")
    ).hexdigest()

    try:
        stored_hash = db.execute(
            text("SELECT password FROM pg WHERE license_number = :license_number"),
            {"license_number": payload.license_number.strip()},
        ).scalar_one_or_none()
    except SQLAlchemyError as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Login service is temporarily unavailable.",
        ) from exc

    if not isinstance(stored_hash, str) or not hmac.compare_digest(
        stored_hash.lower(), submitted_hash
    ):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid license number or password.",
        )

    return PGLoginResponse(authenticated=True)


@router.get("/getroomstatus", response_model=list[RoomStatusResponse])
def get_room_status(pgid: int, db: Session = Depends(get_db)):
    try:
        rooms = db.execute(
            text(
                """
                SELECT
                    room.pgid,
                    room.room_number,
                    room.bathrooms,
                    room.capacity,
                    room.floor_number,
                    room.carpet_area,
                    room.base_rent,
                    (
                        SELECT COUNT(*)
                        FROM student
                        WHERE student.pgid = room.pgid
                          AND student.room_number = room.room_number
                    ) AS occupancy
                FROM room
                WHERE room.pgid = :pgid
                ORDER BY room.room_number
                """
            ),
            {"pgid": pgid},
        ).mappings().all()
    except SQLAlchemyError as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Room status is temporarily unavailable.",
        ) from exc

    return [RoomStatusResponse(**room) for room in rooms]


@router.post("/room/new", response_model=RoomResponse, status_code=status.HTTP_201_CREATED)
def new_room(payload: RoomCreate, db: Session = Depends(get_db)):
    room_row = Room(**payload.model_dump())
    db.add(room_row)
    try:
        db.commit()
        db.refresh(room_row)
    except SQLAlchemyError as exc:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc.orig) if exc.orig else "Database error",
        )
    return room_row