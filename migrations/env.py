from logging.config import fileConfig

from alembic import context

from database.postgres_connection import engine
from database.models import Base


# Alembic configuration
config = context.config


# Configure logging
if config.config_file_name is not None:
    fileConfig(config.config_file_name)


# SQLAlchemy model metadata
target_metadata = Base.metadata


# Exclude tables not managed by BugPilot AI models
def include_object(
    object_,
    name,
    type_,
    reflected,
    compare_to
):

    if type_ == "table" and name == "connection_test":
        return False

    return True


# ----------------------------------------
# OFFLINE MIGRATIONS
# ----------------------------------------

def run_migrations_offline():

    context.configure(
        dialect_name=engine.dialect.name,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={
            "paramstyle": "named"
        },
        compare_type=True,
        compare_server_default=True,
        include_object=include_object
    )

    with context.begin_transaction():

        context.run_migrations()


# ----------------------------------------
# ONLINE MIGRATIONS
# ----------------------------------------

def run_migrations_online():

    with engine.connect() as connection:

        context.configure(
            connection=connection,
            target_metadata=target_metadata,
            compare_type=True,
            compare_server_default=True,
            include_object=include_object
        )

        with context.begin_transaction():

            context.run_migrations()


# ----------------------------------------
# EXECUTE MIGRATION MODE
# ----------------------------------------

if context.is_offline_mode():

    run_migrations_offline()

else:

    run_migrations_online()