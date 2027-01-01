from datetime import datetime

from sqlalchemy import ForeignKey, DateTime, CheckConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class ExecutionSlot(Base):
    __tablename__ = "execution_slots"

    __table_args__ = (
        CheckConstraint(
            "id BETWEEN 1 AND 2",
            name="valid_execution_slot"
        ),
    )

    id: Mapped[int] = mapped_column(
        primary_key=True,
        autoincrement=False
    )

    sandbox_id: Mapped[int | None] = mapped_column(
        ForeignKey("sandbox_instances.id", ondelete="RESTRICT"),
        unique=True,
        nullable=True
    )

    allocated_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True
    )
