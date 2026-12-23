from fastapi import APIRouter
from app.api.v1.endpoints import pg, stats, student

api_router = APIRouter()
api_router.include_router(pg.router, prefix="/pg", tags=["pg"])
api_router.include_router(student.router, prefix="/student", tags=["student"])
api_router.include_router(stats.router, prefix="/stats", tags=["stats"])