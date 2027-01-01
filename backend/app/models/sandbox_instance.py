from datetime import datetime, timezone
from enum import Enum

from sqlalchemy import String, ForeignKey, DateTime
from sqlalchemy import Enum as SQLEnum
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class SandboxState(str, Enum):
    QUEUED = "QUEUED"
    PROVISIONING = "PROVISIONING"
    ACTIVE = "ACTIVE"
    EXPIRED = "EXPIRED"
    ARCHIVING = "ARCHIVING"
    ARCHIVED = "ARCHIVED"
    RESTORING = "RESTORING"
    DESTROYING = "DESTROYING"
    DESTROYED = "DESTROYED"
    FAILED = "FAILED"


class SandboxInstance(Base):
    __tablename__ = "sandbox_instances"

    id: Mapped[int] = mapped_column(primary_key=True)

    request_id: Mapped[int] = mapped_column(
        ForeignKey("sandbox_requests.id"),
        unique=True
    )

    container_id: Mapped[str | None] = mapped_column(
        String(100)
    )

    network_name: Mapped[str | None] = mapped_column(
        String(100)
    )

    volume_name: Mapped[str | None] = mapped_column(
        String(100)
    )

    floci_namespace: Mapped[str | None] = mapped_column(
        String(100)
    )

    state: Mapped[SandboxState] = mapped_column(
        SQLEnum(SandboxState, name="sandbox_state"),
        default=SandboxState.QUEUED
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc)
    )

    started_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True)
    )

    expires_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True)
    )

    archived_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True)
    )

    purge_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True)
    )
