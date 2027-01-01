import logging

from apscheduler.schedulers.blocking import BlockingScheduler

from app.core.database import SessionLocal
from app.services.queue_service import (
    enqueue_approved_requests,
    allocate_slots
)


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s"
)

logger = logging.getLogger(__name__)


def process_queue():
    with SessionLocal() as db:
        try:
            queued = enqueue_approved_requests(db)
            allocated = allocate_slots(db)

            logger.info(
                "New requests queued: %s | Slots allocated: %s",
                queued,
                allocated
            )

        except Exception:
            db.rollback()
            logger.exception("Queue processing failed")


if __name__ == "__main__":
    scheduler = BlockingScheduler(timezone="UTC")

    scheduler.add_job(
        process_queue,
        trigger="interval",
        seconds=10,
        id="sandbox_queue_worker",
        max_instances=1,
        coalesce=True
    )

    logger.info("Shinku Queue Worker started")

    try:
        scheduler.start()
    except (KeyboardInterrupt, SystemExit):
        logger.info("Shinku Queue Worker stopped")
