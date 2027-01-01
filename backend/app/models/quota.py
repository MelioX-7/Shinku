from decimal import Decimal

from sqlalchemy import Integer, Numeric, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class QuotaPolicy(Base):
    __tablename__ = "quota_policies"

    id: Mapped[int] = mapped_column(primary_key=True)

    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id"),
        unique=True,
        nullable=False
    )

    max_cpu: Mapped[Decimal] = mapped_column(
        Numeric(4, 2), default=Decimal("2.00")
    )

    max_ram_mb: Mapped[int] = mapped_column(
        Integer, default=2048
    )

    max_storage_gb: Mapped[int] = mapped_column(
        Integer, default=10
    )

    max_ttl_minutes: Mapped[int] = mapped_column(
        Integer, default=120
    )

    max_sandboxes: Mapped[int] = mapped_column(
        Integer, default=1
    )
