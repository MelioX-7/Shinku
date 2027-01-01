from fastapi import FastAPI, HTTPException
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

from app.core.database import engine
from app.api.auth import router as auth_router
from app.api.admin import router as admin_router
from app.api.resources import router as resource_router
from app.api.templates import router as template_router
from app.api.quota import router as quota_router
from app.api.sandbox_requests import router as sandbox_request_router


app = FastAPI(
    title="Shinku",
    description="Ephemeral Self-Service DevOps Sandbox Orchestrator",
    version="1.0.0"
)


app.include_router(auth_router)
app.include_router(admin_router)
app.include_router(resource_router)
app.include_router(template_router)
app.include_router(quota_router)
app.include_router(sandbox_request_router)


@app.get("/")
def root():
    return {
        "project": "Shinku",
        "status": "Running"
    }


@app.get("/health")
def health_check():
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))

        return {
            "status": "healthy",
            "database": "connected"
        }

    except SQLAlchemyError:
        raise HTTPException(
            status_code=503,
            detail="Database unavailable"
        )
