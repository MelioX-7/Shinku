from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.models.user import User
from app.models.resource import Resource
from app.models.template import SandboxTemplate
from app.models.template_resource import TemplateResource

router = APIRouter(
    prefix="/templates",
    tags=["Sandbox Templates"]
)


@router.get("")
def get_templates(
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):
    templates = db.scalars(
        select(SandboxTemplate)
        .where(SandboxTemplate.is_active.is_(True))
        .order_by(SandboxTemplate.id)
    ).all()

    result = []

    for template in templates:
        resources = db.scalars(
            select(Resource)
            .join(
                TemplateResource,
                Resource.id == TemplateResource.resource_id
            )
            .where(
                TemplateResource.template_id == template.id,
                Resource.is_active.is_(True)
            )
            .order_by(Resource.name)
        ).all()

        result.append({
            "id": template.id,
            "name": template.name,
            "cpu_cores": template.cpu_cores,
            "ram_mb": template.ram_mb,
            "storage_gb": template.storage_gb,
            "default_ttl_minutes": template.default_ttl_minutes,
            "resources": [
                {
                    "id": r.id,
                    "name": r.name,
                    "category": r.category
                }
                for r in resources
            ]
        })

    return result
