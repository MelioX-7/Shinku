from sqlalchemy import select

from app.core.database import SessionLocal
from app.models.resource import Resource


resources = [
    ("Ubuntu", "OS", "Ubuntu Linux environment"),
    ("Debian", "OS", "Debian Linux environment"),
    ("Alpine", "OS", "Lightweight Linux environment"),

    ("Python", "LANGUAGE", "Python development environment"),
    ("Node.js", "LANGUAGE", "Node.js runtime"),
    ("Java", "LANGUAGE", "Java development environment"),
    ("Go", "LANGUAGE", "Go programming environment"),

    ("PostgreSQL", "DATABASE", "Relational database"),
    ("MySQL", "DATABASE", "MySQL database"),
    ("Redis", "DATABASE", "In-memory database"),

    ("Git", "DEVOPS", "Version control system"),
    ("Terraform", "DEVOPS", "Infrastructure as Code"),
    ("Ansible", "DEVOPS", "Configuration automation"),
    ("AWS CLI", "DEVOPS", "AWS command line interface"),

    ("S3", "CLOUD", "Object storage"),
    ("DynamoDB", "CLOUD", "NoSQL database")
]


def seed_resources():
    with SessionLocal() as db:
        for name, category, description in resources:

            existing = db.scalar(
                select(Resource).where(Resource.name == name)
            )

            if existing is None:
                resource = Resource(
                    name=name,
                    category=category,
                    description=description,
                    is_active=True
                )

                db.add(resource)

        db.commit()

        print("Resource seeding completed successfully")


if __name__ == "__main__":
    seed_resources()
