from fastapi import FastAPI

app = FastAPI(title="Website Ping Service")


@app.get("/")
def root():
    return {"message": "Website Ping Service"}
