from sqlalchemy import ForeignKey
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class TemplateResource(Base):
    __tablename__ = "template_resources"

    template_id: Mapped[int] = mapped_column(
        ForeignKey("sandbox_templates.id", ondelete="CASCADE"),
        primary_key=True
    )

    resource_id: Mapped[int] = mapped_column(
        ForeignKey("resource_catalog.id", ondelete="CASCADE"),
        primary_key=True
    )
