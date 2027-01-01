from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session
from decimal import Decimal
from pydantic import BaseModel

from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.models.user import User
from app.models.quota import QuotaPolicy
from app.services.quota_service import validate_quota

router = APIRouter(
    prefix="/quota",
    tags=["Quota Management"]
)


class QuotaCheck(BaseModel):
    cpu: Decimal
    ram_mb: int
    storage_gb: int
    ttl_minutes: int


@router.get("/me")
def get_my_quota(
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):
    quota = db.scalar(
        select(QuotaPolicy).where(
            QuotaPolicy.user_id == user.id
        )
    )

    if quota is None:
        raise HTTPException(
            status_code=404,
            detail="Quota not assigned"
        )

    return {
        "username": user.username,
        "max_cpu": quota.max_cpu,
        "max_ram_mb": quota.max_ram_mb,
        "max_storage_gb": quota.max_storage_gb,
        "max_ttl_minutes": quota.max_ttl_minutes,
        "max_sandboxes": quota.max_sandboxes
    }


@router.post("/check")
def check_quota(
    data: QuotaCheck,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):
    try:
        validate_quota(
            db,
            user.id,
            data.cpu,
            data.ram_mb,
            data.storage_gb,
            data.ttl_minutes
        )

        return {
            "allowed": True,
            "message": "Within quota limits"
        }

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )
