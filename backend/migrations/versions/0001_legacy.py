"""Catalog and the original round-level classification."""
from pathlib import Path

from alembic import op

revision = "0001_legacy"
down_revision = None


def upgrade():
    sql = Path(__file__).parents[1] / "sql" / "0001_legacy.sql"
    with op.get_bind().connection.cursor() as cursor:
        cursor.execute(sql.read_text(encoding="utf-8"))


def downgrade():
    op.execute("DROP TABLE legacy_results, entries, rounds, constructors, drivers, circuits, seasons, rule_scales, rule_sets")
