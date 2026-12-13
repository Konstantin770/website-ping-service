from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from app.core.health import router as health_router
from app.sites.router import router as sites_router
from app.web.router import router as web_router, WEB_DIR


app = FastAPI(title="Website Ping Service")

app.include_router(health_router)
app.include_router(sites_router)
app.include_router(web_router)

app.mount(
    "/static",
    StaticFiles(directory=WEB_DIR / "static"),
    name="static",
)
