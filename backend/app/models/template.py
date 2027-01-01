from decimal import Decimal
from sqlalchemy import String, Integer, Boolean, Numeric
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class SandboxTemplate(Base):
    __tablename__ = "sandbox_templates"

    id: Mapped[int] = mapped_column(primary_key=True)

    name: Mapped[str] = mapped_column(
        String(100), unique=True, nullable=False
    )

    description: Mapped[str] = mapped_column(
        String(255), nullable=False
    )

    cpu_cores: Mapped[Decimal] = mapped_column(
        Numeric(4, 2), nullable=False
    )

    ram_mb: Mapped[int] = mapped_column(
        Integer, nullable=False
    )

    storage_gb: Mapped[int] = mapped_column(
        Integer, nullable=False
    )

    default_ttl_minutes: Mapped[int] = mapped_column(
        Integer, default=60, nullable=False
    )

    is_active: Mapped[bool] = mapped_column(
        Boolean, default=True, nullable=False
    )
