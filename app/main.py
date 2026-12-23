from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse

from app.api.v1.router import api_router

app = FastAPI(title="PG Accommodation Portal")
app.include_router(api_router, prefix="/api/v1")


@app.get("/", include_in_schema=False)
def read_root():
    return FileResponse(Path(__file__).parent / "static" / "index.html")