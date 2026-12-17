"""Run all revisions in the named PostgreSQL database."""

import os

from alembic import context
from sqlalchemy import create_engine, pool


def migrate(connection):
    context.configure(connection=connection, transaction_per_migration=True)
    with context.begin_transaction():
        context.run_migrations()


config = context.config
if "connection" in config.attributes:
    migrate(config.attributes["connection"])
else:
    url = (
        config.get_main_option("sqlalchemy.url")
        or os.getenv("MIGRATION_DATABASE_URL")
        or os.getenv("DATABASE_URL")
    )
    if url is None:
        from app.config import connection_url
        url = connection_url()
    engine = create_engine(url, poolclass=pool.NullPool)
    try:
        with engine.connect() as conn:
            migrate(conn)
    finally:
        engine.dispose()
