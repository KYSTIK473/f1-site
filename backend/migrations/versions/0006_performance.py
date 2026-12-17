"""Indexes for driver, constructor and circuit history on the public profile pages."""

from alembic import op

revision = "0006_performance"
down_revision = "0005_access"
branch_labels = depends_on = None


def upgrade():
    op.create_index("participations_driver_session", "participations", ["driver_id", "session_id"])
    op.create_index("participations_entry_session", "participations", ["entry_id", "session_id"])
    op.create_index("rounds_circuit_season", "rounds", ["circuit_id", "season_id", "number"])


def downgrade():
    op.drop_index("rounds_circuit_season", table_name="rounds")
    op.drop_index("participations_entry_session", table_name="participations")
    op.drop_index("participations_driver_session", table_name="participations")
