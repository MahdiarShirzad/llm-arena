from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text

from app.core.config import settings
from app.routers import models
from app.db import engine

app = FastAPI(title="LLM Arena API", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(models.router)


@app.get("/health")
def health():
    return {"status": "ok"}

@app.get('health/db')
async def health_db():
    async with engine.connect() as conn:
        await conn.execute(text("SELECT 1"))

    return {'db':'ok'}