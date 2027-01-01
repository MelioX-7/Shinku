from logging.config import fileConfig

from alembic import context

from app.core.database import Base, engine
from app.models.user import User

from app.models.resource import Resource
from app.models.template import SandboxTemplate
from app.models.template_resource import TemplateResource
from app.models.quota import QuotaPolicy
from app.models.sandbox_request import SandboxRequest
from app.models.requested_resource import RequestedResource

from app.models.sandbox_instance import SandboxInstance
from app.models.execution_slot import ExecutionSlot

config = context.config

if config.config_file_name is not None:
    fileConfig(config.config_file_name)

target_metadata = Base.metadata


def run_migrations_offline():
    context.configure(
        url=engine.url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"}
    )

    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online():
    with engine.connect() as connection:
        context.configure(
            connection=connection,
            target_metadata=target_metadata
        )

        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
