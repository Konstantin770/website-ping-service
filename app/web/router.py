from pathlib import Path

from fastapi import APIRouter
from fastapi.responses import FileResponse


router = APIRouter()

WEB_DIR = Path(__file__).resolve().parent


@router.get("/", include_in_schema=False)
def index():
    return FileResponse(
        WEB_DIR / "templates" / "index.html",
        media_type="text/html",
    )
