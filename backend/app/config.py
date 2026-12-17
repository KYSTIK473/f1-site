import os

from sqlalchemy.engine import URL


def connection_url(env_key="DATABASE_URL"):
    if value := os.getenv(env_key):
        return value
    return URL.create(
        "postgresql+psycopg",
        username=os.getenv("PGUSER", "f1_web"),
        password=os.getenv("PGPASSWORD"),
        host=os.getenv("PGHOST", "localhost"),
        port=int(os.getenv("PGPORT", "5432")),
        database=os.getenv("PGDATABASE", "f1"),
    ).render_as_string(hide_password=False)
