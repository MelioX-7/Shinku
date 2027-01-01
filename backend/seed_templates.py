from decimal import Decimal
from sqlalchemy import select

from app.core.database import SessionLocal
from app.models.resource import Resource
from app.models.template import SandboxTemplate
from app.models.template_resource import TemplateResource


templates = [
    {
        "name": "Linux Playground",
        "description": "Basic Linux workspace",
        "cpu": "0.50",
        "ram": 512,
        "storage": 1,
        "resources": ["Ubuntu", "Git"]
    },
    {
        "name": "Python Developer",
        "description": "Python development environment",
        "cpu": "1.00",
        "ram": 1024,
        "storage": 5,
        "resources": ["Ubuntu", "Python", "Git", "PostgreSQL"]
    },
    {
        "name": "Web Developer",
        "description": "Web development environment",
        "cpu": "1.00",
        "ram": 1024,
        "storage": 5,
        "resources": ["Ubuntu", "Node.js", "Git", "Redis"]
    },
    {
        "name": "Cloud Engineer",
        "description": "Cloud computing environment",
        "cpu": "1.00",
        "ram": 1024,
        "storage": 5,
        "resources": ["Ubuntu", "AWS CLI", "S3", "DynamoDB"]
    },
    {
        "name": "DevOps Engineer",
        "description": "DevOps automation environment",
        "cpu": "2.00",
        "ram": 2048,
        "storage": 10,
        "resources": ["Ubuntu", "Git", "Terraform", "Ansible"]
    }
]


def seed_templates():
    with SessionLocal() as db:
        for item in templates:
            name = item["name"]

            template = db.scalar(
                select(SandboxTemplate).where(
                    SandboxTemplate.name == name
                )
            )

            if template is None:
                template = SandboxTemplate(
                    name=name,
                    description=item["description"],
                    cpu_cores=Decimal(item["cpu"]),
                    ram_mb=item["ram"],
                    storage_gb=item["storage"],
                    default_ttl_minutes=60,
                    is_active=True
                )

                db.add(template)
                db.flush()

            for resource_name in item["resources"]:
                resource = db.scalar(
                    select(Resource).where(
                        Resource.name == resource_name
                    )
                )

                if resource is None:
                    raise ValueError(
                        f"Resource missing: {resource_name}"
                    )

                mapping = db.get(
                    TemplateResource,
                    (template.id, resource.id)
                )

                if mapping is None:
                    db.add(TemplateResource(
                        template_id=template.id,
                        resource_id=resource.id
                    ))

        db.commit()
        print("Template seeding completed successfully")


if __name__ == "__main__":
    seed_templates()
