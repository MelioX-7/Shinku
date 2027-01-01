from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.models.resource import Resource
from app.models.user import User

router = APIRouter(
    prefix="/resources",
    tags=["Resource Catalog"]
)


@router.get("")
def get_resources(
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):
    resources = db.scalars(
        select(Resource)
        .where(Resource.is_active.is_(True))
        .order_by(Resource.category, Resource.name)
    ).all()

    return [
        {
            "id": resource.id,
            "name": resource.name,
            "category": resource.category,
            "description": resource.description
        }
        for resource in resources
    ]
