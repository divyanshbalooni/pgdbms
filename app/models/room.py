from sqlalchemy import Column, ForeignKey, Integer

from app.database import Base


class Room(Base):
    __tablename__ = "room"

    pgid = Column(
        Integer,
        ForeignKey("pg.pgid", ondelete="CASCADE", onupdate="CASCADE"),
        primary_key=True,
        nullable=False,
    )
    room_number = Column(Integer, primary_key=True, nullable=False)
    bathrooms = Column(Integer, nullable=False)
    capacity = Column(Integer, nullable=False)
    floor_number = Column(Integer, nullable=False)
    carpet_area = Column(Integer, nullable=False)
    base_rent = Column(Integer, nullable=False)
