from sqlalchemy import ForeignKey
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class RequestedResource(Base):
    __tablename__ = "requested_resources"

    request_id: Mapped[int] = mapped_column(
        ForeignKey("sandbox_requests.id", ondelete="CASCADE"),
        primary_key=True
    )

    resource_id: Mapped[int] = mapped_column(
        ForeignKey("resource_catalog.id", ondelete="RESTRICT"),
        primary_key=True
    )
