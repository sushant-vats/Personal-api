from fastapi import FastAPI
from app import config

app = FastAPI(title="Personal API", version="0.1.0")


@app.get("/health")
def health():
    return {
        "status": "ok",
        "env": config.APP_ENV,
        "demo_mode": config.DEMO_MODE,
    }