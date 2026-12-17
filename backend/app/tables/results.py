from sqlalchemy import (
    BigInteger,
    Boolean,
    Column,
    DateTime,
    ForeignKey,
    Integer,
    Numeric,
    Table,
    Text,
    column,
    table,
)
from sqlalchemy.dialects.postgresql import JSONB

from .base import metadata

sessions = Table(
    "sessions",
    metadata,
    Column("id", Integer, primary_key=True),
    Column("round_id", ForeignKey("rounds.id")),
    Column("kind", Text),
    Column("state", Text),
    Column("full_points", Boolean),
    Column("managed", Boolean),
)

participations = Table(
    "participations",
    metadata,
    Column("id", Integer, primary_key=True),
    Column("session_id", ForeignKey("sessions.id")),
    Column("driver_id", ForeignKey("drivers.id")),
    Column("entry_id", ForeignKey("entries.id")),
)

result_statuses = Table(
    "result_statuses",
    metadata,
    Column("code", Text, primary_key=True),
    Column("label", Text),
    Column("confirms_start", Boolean),
    Column("scores_zero", Boolean),
)

race_results = Table(
    "race_results",
    metadata,
    Column("participation_id", ForeignKey("participations.id"), primary_key=True),
    Column("grid", Integer),
    Column("position", Integer),
    Column("status", ForeignKey("result_statuses.code")),
    Column("fastest_lap", Boolean),
)

qualifying_results = Table(
    "qualifying_results",
    metadata,
    Column("participation_id", ForeignKey("participations.id"), primary_key=True),
    Column("position", Integer),
    Column("q1_ms", Integer),
    Column("q2_ms", Integer),
    Column("q3_ms", Integer),
)

audit_log = Table(
    "audit_log",
    metadata,
    Column("id", BigInteger, primary_key=True),
    Column("entity", Text),
    Column("entity_id", Integer),
    Column("operation", Text),
    Column("actor", Text),
    Column("before_data", JSONB),
    Column("after_data", JSONB),
    Column("created_at", DateTime(timezone=True)),
)

# v_protocol is the published subset of v_session_results. The history view
# extends those same columns with display names.
v_session_results = table(
    "v_session_results",
    column("participation_id", Integer),
    column("session_id", Integer),
    column("kind", Text),
    column("state", Text),
    column("round_id", Integer),
    column("season_id", Integer),
    column("driver_id", Integer),
    column("entry_id", Integer),
    column("constructor_id", Integer),
    column("grid", Integer),
    column("position", Integer),
    column("status", Text),
    column("fastest_lap", Boolean),
    column("q1_ms", Integer),
    column("q2_ms", Integer),
    column("q3_ms", Integer),
    column("historical_points", Numeric(6, 2)),
    column("modern_points", Numeric(6, 2)),
    column("modern_year", Integer),
    column("round_number", Integer),
    column("round_name", Text),
    column("circuit_id", Integer),
    column("year", Integer),
)

v_protocol = table("v_protocol", *(column(c.name, c.type) for c in v_session_results.c))

v_driver_history = table(
    "v_driver_history",
    *(column(c.name, c.type) for c in v_protocol.c),
    column("driver_name", Text),
    column("constructor_name", Text),
    column("circuit_name", Text),
)
