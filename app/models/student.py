from sqlalchemy import Column, ForeignKey, Integer, String

from app.database import Base


class Student(Base):
    __tablename__ = "student"

    pid = Column(Integer, primary_key=True, nullable=False)
    sid = Column(String(11), nullable=False)
    university = Column(String(50), nullable=False)
    pgid = Column(Integer, ForeignKey("pg.pgid"), nullable=False)
    room_number = Column(Integer, nullable=False)