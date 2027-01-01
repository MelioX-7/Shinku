from sqlalchemy import select

from app.core.database import SessionLocal
from app.models.user import User, UserRole
from app.models.quota import QuotaPolicy


def seed_quotas():
    with SessionLocal() as db:

        developers = db.scalars(
            select(User).where(User.role == UserRole.DEV)
        ).all()

        for developer in developers:

            existing = db.scalar(
                select(QuotaPolicy).where(
                    QuotaPolicy.user_id == developer.id
                )
            )

            if existing is None:
                quota = QuotaPolicy(
                    user_id=developer.id
                )

                db.add(quota)

        db.commit()

        print("Default quotas assigned successfully")


if __name__ == "__main__":
    seed_quotas()
