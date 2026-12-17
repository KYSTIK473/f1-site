"""Score confirmed unclassified starters and retain genuinely unknown outcomes."""
from pathlib import Path

from alembic import op

revision = "0009_unclassified"
down_revision = "0008_calendar"
branch_labels = depends_on = None


def upgrade():
    sql = Path(__file__).parents[1] / "sql" / "0009_unclassified.sql"
    with op.get_bind().connection.cursor() as cursor:
        cursor.execute(sql.read_text(encoding="utf-8"))


def downgrade():
    raise RuntimeError("The preceding schema cannot represent a confirmed unclassified start")
