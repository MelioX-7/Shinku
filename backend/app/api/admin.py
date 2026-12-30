from fastapi import APIRouter, Depends, HTTPException, Response
from sqlalchemy import select, or_
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.core.database import get_db
from app.core.dependencies import require_admin
from app.core.security import (
    generate_temporary_password,
    hash_password
)
from app.models.user import User, UserRole
from app.schemas.user import UserCreate

router = APIRouter(prefix="/admin", tags=["Admin"])


@router.post("/developers", status_code=201)
def create_developer(
    data: UserCreate,
    response: Response,
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin)
):
    existing_user = db.scalar(
        select(User).where(
            or_(
                User.username == data.username,
                User.email == data.email
            )
        )
    )

    if existing_user:
        raise HTTPException(
            status_code=409,
            detail="Username or email already exists"
        )

    temporary_password = generate_temporary_password()

    developer = User(
        username=data.username,
        email=str(data.email),
        password_hash=hash_password(temporary_password),
        role=UserRole.DEV,
        is_active=True,
        must_change_password=True
    )

    try:
        db.add(developer)
        db.commit()
        db.refresh(developer)

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Account creation conflict"
        )

    response.headers["Cache-Control"] = "no-store"

    return {
        "message": "Developer created successfully",
        "id": developer.id,
        "username": developer.username,
        "email": developer.email,
        "temporary_password": temporary_password,
        "must_change_password": True
    }

@router.post("/developers/{user_id}/reset-password")
def reset_developer_password(
    user_id: int,
    response: Response,
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin)
):
    user = db.get(User, user_id)

    if not user or user.role != UserRole.DEV:
        raise HTTPException(
            status_code=404,
            detail="Developer not found"
        )

    temporary_password = generate_temporary_password()

    user.password_hash = hash_password(temporary_password)
    user.must_change_password = True

    db.commit()

    response.headers["Cache-Control"] = "no-store"

    return {
        "message": "Password reset successfully",
        "username": user.username,
        "temporary_password": temporary_password,
        "must_change_password": True
    }
