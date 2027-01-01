from sqlalchemy import select
from sqlalchemy.orm import Session
from sqlalchemy.dialects.postgresql import insert

from app.models.sandbox_request import SandboxRequest, RequestStatus
from app.models.sandbox_instance import SandboxInstance, SandboxState
from datetime import datetime, timezone
from sqlalchemy import func

from app.models.execution_slot import ExecutionSlot
from app.models.quota import QuotaPolicy
from app.models.user import User

def enqueue_approved_requests(db: Session):
    try:
        requests = db.scalars(
            select(SandboxRequest)
            .where(
                SandboxRequest.status == RequestStatus.APPROVED,
                ~select(SandboxInstance.id)
                .where(SandboxInstance.request_id == SandboxRequest.id)
                .exists()
            )
            .order_by(
                SandboxRequest.reviewed_at.asc(),
                SandboxRequest.id.asc()
            )
            .with_for_update(skip_locked=True)
        ).all()

        queued = 0

        for request in requests:
            statement = (
                insert(SandboxInstance)
                .values(
                    request_id=request.id,
                    state=SandboxState.QUEUED
                )
                .on_conflict_do_nothing(
                    index_elements=["request_id"]
                )
                .returning(SandboxInstance.id)
            )

            if db.scalar(statement) is not None:
                queued += 1

        db.commit()

        return queued

    except Exception:
        db.rollback()
        raise

def allocate_slots(db: Session):
    allocated = []

    try:
        slots = db.scalars(
            select(ExecutionSlot)
            .order_by(ExecutionSlot.id)
            .with_for_update()
            .execution_options(populate_existing=True)
        ).all()

        free_slots = [
            slot for slot in slots
            if slot.sandbox_id is None
        ]

        if not free_slots:
            db.commit()
            return []

        instances = db.scalars(
            select(SandboxInstance)
            .join(
                SandboxRequest,
                SandboxInstance.request_id == SandboxRequest.id
            )
            .where(
                SandboxInstance.state == SandboxState.QUEUED,
                SandboxRequest.status == RequestStatus.APPROVED
            )
            .order_by(
                SandboxRequest.reviewed_at.asc(),
                SandboxRequest.id.asc()
            )
            .with_for_update(of=SandboxInstance)
        ).all()

        for instance in instances:

            if not free_slots:
                break

            request = db.get(
                SandboxRequest,
                instance.request_id
            )

            quota = db.scalar(
                select(QuotaPolicy).where(
                    QuotaPolicy.user_id == request.user_id
                )
            )

            if quota is None:
                continue

            occupied = db.scalar(
                select(func.count())
                .select_from(ExecutionSlot)
                .join(
                    SandboxInstance,
                    ExecutionSlot.sandbox_id == SandboxInstance.id
                )
                .join(
                    SandboxRequest,
                    SandboxInstance.request_id == SandboxRequest.id
                )
                .where(
                    SandboxRequest.user_id == request.user_id
                )
            )

            if occupied >= quota.max_sandboxes:
                continue

            slot = free_slots.pop(0)

            slot.sandbox_id = instance.id
            slot.allocated_at = datetime.now(timezone.utc)

            instance.state = SandboxState.PROVISIONING

            db.flush()

            allocated.append({
                "slot_id": slot.id,
                "sandbox_id": instance.id,
                "request_id": instance.request_id
            })

        db.commit()
        return allocated

    except Exception:
        db.rollback()
        raise

def release_slot(db: Session, sandbox_id: int):
    try:
        slot = db.scalar(
            select(ExecutionSlot)
            .where(ExecutionSlot.sandbox_id == sandbox_id)
            .with_for_update()
            .execution_options(populate_existing=True)
        )

        if slot is None:
            db.rollback()
            return None

        instance = db.scalar(
            select(SandboxInstance)
            .where(SandboxInstance.id == sandbox_id)
            .with_for_update()
            .execution_options(populate_existing=True)
        )

        if instance is None:
            raise ValueError("Sandbox not found")

        allowed_states = {
            SandboxState.ARCHIVED,
            SandboxState.DESTROYED
        }

        if instance.state not in allowed_states:
            raise ValueError(
                "Sandbox cleanup must complete before slot release"
            )

        slot_id = slot.id

        slot.sandbox_id = None
        slot.allocated_at = None

        db.commit()

        return {
            "message": "Execution slot released",
            "slot_id": slot_id,
            "sandbox_id": sandbox_id
        }

    except Exception:
        db.rollback()
        raise
