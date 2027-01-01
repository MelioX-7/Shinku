from datetime import datetime, timezone
from decimal import Decimal
from enum import Enum

from sqlalchemy import String, Integer, Numeric, ForeignKey, DateTime
from sqlalchemy import Enum as SQLEnum
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class RequestStatus(str, Enum):
    PENDING = "PENDING"
    APPROVED = "APPROVED"
    REJECTED = "REJECTED"
    QUEUED = "QUEUED"


class SandboxRequest(Base):
    __tablename__ = "sandbox_requests"

    id: Mapped[int] = mapped_column(primary_key=True)

    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id"), nullable=False
    )

    template_id: Mapped[int | None] = mapped_column(
        ForeignKey("sandbox_templates.id"), nullable=True
    )

    name: Mapped[str] = mapped_column(String(100))

    cpu_cores: Mapped[Decimal] = mapped_column(Numeric(4, 2))

    ram_mb: Mapped[int] = mapped_column(Integer)

    storage_gb: Mapped[int] = mapped_column(Integer)

    ttl_minutes: Mapped[int] = mapped_column(Integer)

    reason: Mapped[str] = mapped_column(String(500))

    status: Mapped[RequestStatus] = mapped_column(
        SQLEnum(RequestStatus, name="request_status"),
        default=RequestStatus.PENDING
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc)
    )

    reviewed_by: Mapped[int | None] = mapped_column(
        ForeignKey("users.id"),
        nullable=True
    )

    reviewed_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True
    )

    admin_remarks: Mapped[str | None] = mapped_column(
        String(500),
        nullable=True
    )
