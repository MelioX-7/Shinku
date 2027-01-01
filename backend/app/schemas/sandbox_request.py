from decimal import Decimal
from pydantic import BaseModel, Field


class SandboxRequestCreate(BaseModel):
    name: str = Field(min_length=3, max_length=100)

    template_id: int | None = Field(default=None, gt=0)

    resource_ids: list[int] = Field(default_factory=list)

    cpu_cores: Decimal = Field(gt=0, decimal_places=2)

    ram_mb: int = Field(gt=0)

    storage_gb: int = Field(gt=0)

    ttl_minutes: int = Field(gt=0)

    reason: str = Field(min_length=10, max_length=500)
