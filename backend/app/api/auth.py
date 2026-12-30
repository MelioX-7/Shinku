from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import select

from fastapi.security import HTTPAuthorizationCredentials
from app.core.dependencies import bearer
from app.core.security import verify_token
from app.schemas.user import PasswordChange

from app.core.database import get_db
from app.models.user import User
from app.schemas.user import UserLogin
from app.core.security import (
    verify_password,
    hash_password,
    create_access_token,
    generate_temporary_password
)

router = APIRouter(prefix="/auth", tags=["Authentication"])

DUMMY_HASH = hash_password(generate_temporary_password())


@router.post("/login")
def login(data: UserLogin, db: Session = Depends(get_db)):

    user = db.scalar(
        select(User).where(User.email == data.email)
    )

    if user is None:
        verify_password(data.password, DUMMY_HASH)
        raise HTTPException(
            status_code=401,
            detail="Invalid credentials"
        )

    if not verify_password(data.password, user.password_hash) or not user.is_active:
        raise HTTPException(
            status_code=401,
            detail="Invalid credentials"
        )

    token = create_access_token(
        user.id,
        user.must_change_password
    )

    return {
        "access_token": token,
        "token_type": "bearer",
        "username": user.username,
        "role": user.role,
        "must_change_password": user.must_change_password
    }

@router.post("/change-password")
def change_password(
    data: PasswordChange,
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer),
    db: Session = Depends(get_db)
):
    if not credentials:
        raise HTTPException(
            status_code=401,
            detail="Authentication required"
        )

    payload = verify_token(
        credentials.credentials,
        purpose="password_change"
    )

    if not payload:
        raise HTTPException(
            status_code=401,
            detail="Invalid or expired token"
        )

    user = db.scalar(
        select(User)
        .where(User.id == int(payload["sub"]))
        .with_for_update()
    )

    if not user or not user.is_active:
        raise HTTPException(
            status_code=401,
            detail="Account unavailable"
        )

    if not user.must_change_password:
        raise HTTPException(
            status_code=403,
            detail="Password already changed"
        )

    if not verify_password(
        data.current_password,
        user.password_hash
    ):
        raise HTTPException(
            status_code=400,
            detail="Incorrect current password"
        )

    if data.new_password != data.confirm_password:
        raise HTTPException(
            status_code=400,
            detail="Passwords do not match"
        )

    if data.current_password == data.new_password:
        raise HTTPException(
            status_code=400,
            detail="New password must be different"
        )

    user.password_hash = hash_password(data.new_password)
    user.must_change_password = False

    db.commit()

    return {
        "message": "Password changed successfully. Please login again."
    }
