import logging

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.exc import SQLAlchemyError

from app.api.v1.router import api_router
from app.core.config import get_settings
from app.db.init_db import init_db
from app.middlewares.rate_limit import InMemoryRateLimitMiddleware

settings = get_settings()
app = FastAPI(title=settings.app_name)
logger = logging.getLogger("datasense")

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins(),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.add_middleware(InMemoryRateLimitMiddleware, requests_per_minute=240)


@app.on_event("startup")
def on_startup() -> None:
    try:
        init_db()
    except SQLAlchemyError as exc:
        logger.warning("Database initialization skipped: %s", exc)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/")
def root() -> dict[str, str]:
    return {
        "message": "DataSense AI API is running",
        "docs": "/docs",
        "api_prefix": settings.api_v1_prefix,
    }


app.include_router(api_router, prefix=settings.api_v1_prefix)
