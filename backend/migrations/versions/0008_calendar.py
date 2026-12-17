"""Keep the source calendar day of each Grand Prix when available."""

from alembic import op
import sqlalchemy as sa

revision = "0008_calendar"
down_revision = "0007_archive_coverage"
branch_labels = depends_on = None


def upgrade():
    op.add_column("rounds", sa.Column("race_date", sa.Date(), nullable=True))


def downgrade():
    op.drop_column("rounds", "race_date")
