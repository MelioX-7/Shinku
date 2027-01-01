from decimal import Decimal
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.quota import QuotaPolicy


def validate_quota(
    db: Session,
    user_id: int,
    cpu: Decimal,
    ram_mb: int,
    storage_gb: int,
    ttl_minutes: int
):
    quota = db.scalar(
        select(QuotaPolicy).where(
            QuotaPolicy.user_id == user_id
        )
    )

    if quota is None:
        raise ValueError("Quota policy not assigned")

    if cpu <= 0 or cpu > quota.max_cpu:
        raise ValueError("Invalid CPU allocation")

    if ram_mb <= 0 or ram_mb > quota.max_ram_mb:
        raise ValueError("Invalid RAM allocation")

    if storage_gb <= 0 or storage_gb > quota.max_storage_gb:
        raise ValueError("Invalid storage allocation")

    if ttl_minutes <= 0 or ttl_minutes > quota.max_ttl_minutes:
        raise ValueError("Invalid TTL duration")

    return True
