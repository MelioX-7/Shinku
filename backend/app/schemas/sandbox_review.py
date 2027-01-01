from pydantic import BaseModel, Field


class SandboxApproval(BaseModel):
    remarks: str | None = Field(
        default=None,
        max_length=500
    )


class SandboxRejection(BaseModel):
    remarks: str = Field(
        min_length=5,
        max_length=500
    )
