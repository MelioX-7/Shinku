from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.sandbox_request import SandboxRequest, RequestStatus


def review_sandbox_request(
    db: Session,
    request_id: int,
    admin_id: int,
    approved: bool,
    remarks: str | None = None
):
    try:
        request = db.scalar(
            select(SandboxRequest)
            .where(SandboxRequest.id == request_id)
            .with_for_update()
            .execution_options(populate_existing=True)
        )

        if request is None:
            raise LookupError("Sandbox request not found")

        if request.status != RequestStatus.PENDING:
            raise ValueError("Request already reviewed")

        if not approved and (
            not remarks or len(remarks.strip()) < 5
        ):
            raise ValueError("Rejection reason is required")

        request.status = (
            RequestStatus.APPROVED
            if approved
            else RequestStatus.REJECTED
        )

        request.reviewed_by = admin_id
        request.reviewed_at = datetime.now(timezone.utc)
        request.admin_remarks = remarks.strip() if remarks else None

        db.commit()
        db.refresh(request)

        return request

    except Exception:
        db.rollback()
        raise
