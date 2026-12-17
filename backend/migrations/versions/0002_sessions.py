"""Move existing classifications into session-specific participation records."""
from pathlib import Path

from alembic import op

revision = "0002_sessions"
down_revision = "0001_legacy"


def upgrade():
    sql = Path(__file__).parents[1] / "sql" / "0002_sessions.sql"
    with op.get_bind().connection.cursor() as cursor:
        cursor.execute(sql.read_text(encoding="utf-8"))


def downgrade():
    raise RuntimeError("The round-only schema cannot represent sprint and qualifying data")
