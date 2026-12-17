"""SQLAlchemy query mappings for the PostgreSQL schema managed by Alembic."""

from .analytics import driver_career, report_refresh
from .auth import admin_sessions, admin_users
from .base import metadata
from .catalog import (
    circuits,
    constructors,
    drivers,
    entries,
    rounds,
    rule_sets,
    seasons,
)
from .game import quiz_questions
from .imports import (
    archive_omissions,
    import_batches,
    import_conflicts,
    import_keys,
    manual_fields,
)
from .results import (
    audit_log,
    participations,
    qualifying_results,
    race_results,
    result_statuses,
    sessions,
    v_driver_history,
    v_protocol,
    v_session_results,
)

__all__ = [
    "admin_sessions",
    "admin_users",
    "archive_omissions",
    "audit_log",
    "circuits",
    "constructors",
    "driver_career",
    "drivers",
    "entries",
    "import_batches",
    "import_conflicts",
    "import_keys",
    "manual_fields",
    "metadata",
    "participations",
    "qualifying_results",
    "quiz_questions",
    "race_results",
    "report_refresh",
    "result_statuses",
    "rounds",
    "rule_sets",
    "seasons",
    "sessions",
    "v_driver_history",
    "v_protocol",
    "v_session_results",
]
