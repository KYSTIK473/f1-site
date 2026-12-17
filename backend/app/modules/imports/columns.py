"""Provider-owned columns, and the two projections exposed by the HTTP journal."""

from app.tables import (
    circuits,
    constructors,
    drivers,
    import_batches,
    import_conflicts,
    participations,
    qualifying_results,
    race_results,
    rounds,
    seasons,
    sessions,
)

IMPORT_TABLES = {
    table.name: table
    for table in (
        drivers,
        constructors,
        circuits,
        seasons,
        rounds,
        sessions,
        race_results,
        qualifying_results,
        participations,
    )
}
CATALOG = {
    "drivers": ("name", "nationality"),
    "constructors": ("name", "predecessor_id"),
    "circuits": ("name", "country"),
    "seasons": ("name", "year", "rule_id"),
    "rounds": ("season_id", "circuit_id", "number", "name", "race_date"),
    "sessions": ("round_id", "kind", "full_points"),
}
RESULTS = {
    "race_results": ("position", "grid", "status", "fastest_lap"),
    "qualifying_results": ("position", "q1_ms", "q2_ms", "q3_ms"),
}
BATCH_FIELDS = tuple(
    import_batches.c[name]
    for name in (
        "id",
        "source",
        "filename",
        "state",
        "created_at",
        "processed",
        "conflicts",
        "error",
    )
)
CONFLICT_FIELDS = tuple(
    import_conflicts.c[name]
    for name in (
        "id",
        "batch_id",
        "entity",
        "entity_id",
        "field",
        "current_value",
        "proposed_value",
        "state",
    )
)
