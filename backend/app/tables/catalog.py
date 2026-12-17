from sqlalchemy import Boolean, Column, Date, ForeignKey, Integer, Numeric, Table, Text

from .base import metadata

rule_sets = Table(
    "rule_sets",
    metadata,
    Column("id", Integer, primary_key=True),
    Column("name", Text),
    Column("year", Integer),
    Column("active", Boolean),
    Column("supported", Boolean),
    Column("fastest_bonus", Numeric(5, 2)),
    Column("fastest_top", Integer),
)

seasons = Table(
    "seasons",
    metadata,
    Column("id", Integer, primary_key=True),
    Column("year", Integer),
    Column("name", Text),
    Column("rule_id", ForeignKey("rule_sets.id")),
)

circuits = Table(
    "circuits",
    metadata,
    Column("id", Integer, primary_key=True),
    Column("name", Text),
    Column("country", Text),
)

drivers = Table(
    "drivers",
    metadata,
    Column("id", Integer, primary_key=True),
    Column("name", Text),
    Column("nationality", Text),
)

constructors = Table(
    "constructors",
    metadata,
    Column("id", Integer, primary_key=True),
    Column("name", Text),
    Column("predecessor_id", ForeignKey("constructors.id")),
)

rounds = Table(
    "rounds",
    metadata,
    Column("id", Integer, primary_key=True),
    Column("season_id", ForeignKey("seasons.id")),
    Column("circuit_id", ForeignKey("circuits.id")),
    Column("number", Integer),
    Column("name", Text),
    Column("race_date", Date),
)

entries = Table(
    "entries",
    metadata,
    Column("id", Integer, primary_key=True),
    Column("season_id", ForeignKey("seasons.id")),
    Column("constructor_id", ForeignKey("constructors.id")),
)
