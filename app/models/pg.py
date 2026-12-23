from sqlalchemy import Column, ForeignKey, Integer, String, Date
from sqlalchemy.orm import relationship
from app.database import Base


class PG(Base):
    __tablename__ = "pg"

    pgid = Column(Integer, primary_key=True, nullable=False)
    address_first_line = Column(String(50), nullable=False)
    address_second_line = Column(String(50), nullable=False)
    pincode = Column(Integer, nullable=False)
    license_number = Column(String(25), nullable=False)
    fire_noc_number = Column(String(25), nullable=False)
    structural_audit_number = Column(String(25), nullable=False)
    number_of_cctv = Column(Integer, nullable=False)
    number_of_exits = Column(Integer, nullable=False)
    number_of_floors = Column(Integer, nullable=False)
    construction_date = Column(Date, nullable=False)