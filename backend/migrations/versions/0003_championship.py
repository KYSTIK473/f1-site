"""Versioned scoring, locked championship operations and read models."""
from pathlib import Path

from alembic import op

revision = "0003_championship"
down_revision = "0002_sessions"


def upgrade():
    directory = Path(__file__).parents[1] / "sql"
    with op.get_bind().connection.cursor() as cursor:
        for name in ("rules", "guards", "operations", "reports", "privileges"):
            cursor.execute((directory / f"0003_{name}.sql").read_text(encoding="utf-8"))


def downgrade():
    raise RuntimeError("Downgrading would discard versioned points and audit history")
