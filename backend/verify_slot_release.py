from sqlalchemy.orm import Session

from app.core.database import engine
from app.models.sandbox_instance import SandboxInstance, SandboxState
from app.models.execution_slot import ExecutionSlot
from app.services.queue_service import release_slot, allocate_slots


with engine.connect() as connection:
    transaction = connection.begin()

    try:
        with Session(
            bind=connection,
            join_transaction_mode="create_savepoint"
        ) as db:

            sandbox = db.get(SandboxInstance, 1)

            assert sandbox.state == SandboxState.PROVISIONING

            sandbox.state = SandboxState.ARCHIVED
            db.commit()

            print("Sandbox 1 archive simulated")

            result = release_slot(db, 1)
            print("Release result:", result)

            assert result["slot_id"] == 1

            allocated = allocate_slots(db)
            print("New allocation:", allocated)

            slot = db.get(ExecutionSlot, 1)

            assert slot.sandbox_id == 2

            print("Slot reassignment test passed")

    finally:
        transaction.rollback()
        print("Original database state restored")
