from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.user import User
from app.models.resource import Resource
from app.models.template import SandboxTemplate
from app.models.template_resource import TemplateResource
from app.models.sandbox_request import SandboxRequest, RequestStatus
from app.models.requested_resource import RequestedResource

from app.schemas.sandbox_request import SandboxRequestCreate
from app.services.quota_service import validate_quota


def create_sandbox_request(
    db: Session,
    user_id: int,
    data: SandboxRequestCreate
):
    resource_ids = data.resource_ids

    if data.template_id is not None:

        if resource_ids:
            raise ValueError("Choose either template or custom resources")

        template = db.get(SandboxTemplate, data.template_id)

        if not template or not template.is_active:
            raise ValueError("Invalid or inactive template")

        resource_ids = list(db.scalars(
            select(TemplateResource.resource_id).where(
                TemplateResource.template_id == data.template_id
            )
        ))

    if not resource_ids:
        raise ValueError("Select at least one resource")

    if len(resource_ids) != len(set(resource_ids)):
        raise ValueError("Duplicate resources selected")

    resources = db.scalars(
        select(Resource).where(
            Resource.id.in_(resource_ids),
            Resource.is_active.is_(True)
        )
    ).all()

    if len(resources) != len(resource_ids):
        raise ValueError("Invalid or inactive resources")

    os_count = sum(
        1 for resource in resources
        if resource.category.upper() == "OS"
    )

    if os_count != 1:
        raise ValueError("Select exactly one operating system")

    validate_quota(
        db=db,
        user_id=user_id,
        cpu=data.cpu_cores,
        ram_mb=data.ram_mb,
        storage_gb=data.storage_gb,
        ttl_minutes=data.ttl_minutes
    )

    try:
        request = SandboxRequest(
            user_id=user_id,
            template_id=data.template_id,
            name=data.name,
            cpu_cores=data.cpu_cores,
            ram_mb=data.ram_mb,
            storage_gb=data.storage_gb,
            ttl_minutes=data.ttl_minutes,
            reason=data.reason,
            status=RequestStatus.PENDING
        )

        db.add(request)
        db.flush()

        for resource_id in resource_ids:
            db.add(
                RequestedResource(
                    request_id=request.id,
                    resource_id=resource_id
                )
            )

        db.commit()
        db.refresh(request)

        return request

    except Exception:
        db.rollback()
        raise

