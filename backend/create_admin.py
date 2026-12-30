from getpass import getpass

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from pydantic import ValidationError

from app.core.database import SessionLocal
from app.core.security import hash_password
from app.models.user import User, UserRole
from app.schemas.user import UserCreate


def create_admin():
    with SessionLocal() as db:

        existing_admin = db.scalar(
            select(User).where(User.role == UserRole.ADMIN)
        )

        if existing_admin:
            print("Admin account already exists.")
            return

        try:
            data = UserCreate(
                username=input("Enter admin username: ").strip(),
                email=input("Enter admin email: ").strip()
            )
        except ValidationError as error:
            print(error)
            return

        password = getpass("Enter admin password: ")
        confirm = getpass("Confirm password: ")

        if password != confirm:
            print("Passwords do not match.")
            return

        if not 15 <= len(password) <= 128:
            print("Password must contain 15 to 128 characters.")
            return

        admin = User(
            username=data.username,
            email=str(data.email),
            password_hash=hash_password(password),
            role=UserRole.ADMIN,
            is_active=True,
            must_change_password=False
        )

        try:
            db.add(admin)
            db.commit()
            print("Shinku admin created successfully.")
        except IntegrityError:
            db.rollback()
            print("Username or email already exists.")


if __name__ == "__main__":
    create_admin()
