from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import select

from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.models.user import User, UserRole
from app.models.sandbox_request import SandboxRequest
from app.schemas.sandbox_request import SandboxRequestCreate
from app.services.sandbox_request_service import create_sandbox_request


router = APIRouter(
    prefix="/sandbox-requests",
    tags=["Sandbox Requests"]
)


@router.post("", status_code=201)
def submit_request(
    data: SandboxRequestCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    if current_user.role != UserRole.DEV:
        raise HTTPException(
            status_code=403,
            detail="Only developers can request sandboxes"
        )

    try:
        request = create_sandbox_request(
            db=db,
            user_id=current_user.id,
            data=data
        )

        return {
            "message": "Sandbox request submitted successfully",
            "request_id": request.id,
            "name": request.name,
            "status": request.status
        }

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        ) from error


@router.get("/me")
def get_my_requests(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    if current_user.role != UserRole.DEV:
        raise HTTPException(
            status_code=403,
            detail="Developer access required"
        )

    return db.scalars(
        select(SandboxRequest)
        .where(SandboxRequest.user_id == current_user.id)
        .order_by(SandboxRequest.created_at.desc())
    ).all()
