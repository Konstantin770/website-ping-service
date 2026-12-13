from fastapi import FastAPI

from app.sites.router import router as sites_router


app = FastAPI(title="Website Ping Service")

app.include_router(sites_router)


@app.get("/")
def root():
    return {"message": "Website Ping Service"}
