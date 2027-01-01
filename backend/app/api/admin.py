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

from app.models.sandbox_request import SandboxRequest, RequestStatus
from app.models.requested_resource import RequestedResource
from app.models.resource import Resource

from app.schemas.sandbox_review import SandboxApproval, SandboxRejection
from app.services.sandbox_review_service import review_sandbox_request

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

@router.get("/sandbox-requests/pending")
def get_pending_requests(
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin)
):
    requests = db.execute(
        select(SandboxRequest, User.username)
        .join(User, SandboxRequest.user_id == User.id)
        .where(SandboxRequest.status == RequestStatus.PENDING)
        .order_by(SandboxRequest.created_at.asc())
    ).all()

    result = []

    for request, username in requests:

        resources = db.scalars(
            select(Resource.name)
            .join(
                RequestedResource,
                Resource.id == RequestedResource.resource_id
            )
            .where(RequestedResource.request_id == request.id)
            .order_by(Resource.id)
        ).all()

        result.append({
            "request_id": request.id,
            "developer": username,
            "sandbox_name": request.name,
            "resources": list(resources),
            "cpu_cores": request.cpu_cores,
            "ram_mb": request.ram_mb,
            "storage_gb": request.storage_gb,
            "ttl_minutes": request.ttl_minutes,
            "reason": request.reason,
            "status": request.status,
            "created_at": request.created_at
        })

    return result

@router.post("/sandbox-requests/{request_id}/approve")
def approve_sandbox(
    request_id: int,
    data: SandboxApproval,
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin)
):
    try:
        request = review_sandbox_request(
            db=db,
            request_id=request_id,
            admin_id=admin.id,
            approved=True,
            remarks=data.remarks
        )

        return {
            "message": "Sandbox request approved",
            "request_id": request.id,
            "status": request.status,
            "reviewed_by": request.reviewed_by,
            "reviewed_at": request.reviewed_at,
            "remarks": request.admin_remarks
        }

    except LookupError as error:
        raise HTTPException(status_code=404, detail=str(error))

    except ValueError as error:
        raise HTTPException(status_code=409, detail=str(error))


@router.post("/sandbox-requests/{request_id}/reject")
def reject_sandbox(
    request_id: int,
    data: SandboxRejection,
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin)
):
    try:
        request = review_sandbox_request(
            db=db,
            request_id=request_id,
            admin_id=admin.id,
            approved=False,
            remarks=data.remarks
        )

        return {
            "message": "Sandbox request rejected",
            "request_id": request.id,
            "status": request.status,
            "reviewed_by": request.reviewed_by,
            "reviewed_at": request.reviewed_at,
            "remarks": request.admin_remarks
        }

    except LookupError as error:
        raise HTTPException(status_code=404, detail=str(error))

    except ValueError as error:
        raise HTTPException(status_code=409, detail=str(error))
