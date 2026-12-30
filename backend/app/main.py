from fastapi import FastAPI, HTTPException
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from app.core.database import engine
from app.api.auth import router as auth_router
from app.api.admin import router as admin_router

app = FastAPI(
    title="Shinku",
    description="Ephemeral Self-Service DevOps Sandbox Orchestrator",
    version="1.0.0"
)
app.include_router(auth_router)
app.include_router(admin_router)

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
