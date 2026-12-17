from sqlalchemy import Column, DateTime, ForeignKey, Integer, Table, Text
from sqlalchemy.dialects.postgresql import JSONB

from .base import metadata

import_batches = Table(
    "import_batches",
    metadata,
    Column("id", Integer, primary_key=True),
    Column("source", Text),
    Column("filename", Text),
    Column("state", Text),
    Column("processed", Integer),
    Column("conflicts", Integer),
    Column("error", Text),
    Column("created_at", DateTime(timezone=True)),
)

import_keys = Table(
    "import_keys",
    metadata,
    Column("source", Text, primary_key=True),
    Column("entity", Text, primary_key=True),
    Column("external_key", Text, primary_key=True),
    Column("entity_id", Integer),
    Column("batch_id", ForeignKey("import_batches.id")),
)

manual_fields = Table(
    "manual_fields",
    metadata,
    Column("entity", Text, primary_key=True),
    Column("entity_id", Integer, primary_key=True),
    Column("field", Text, primary_key=True),
)

import_conflicts = Table(
    "import_conflicts",
    metadata,
    Column("id", Integer, primary_key=True),
    Column("batch_id", ForeignKey("import_batches.id")),
    Column("source", Text),
    Column("entity", Text),
    Column("entity_id", Integer),
    Column("field", Text),
    Column("current_value", JSONB),
    Column("proposed_value", JSONB),
    Column("state", Text),
    Column("resolved_by", Text),
    Column("resolved_at", DateTime(timezone=True)),
)

archive_omissions = Table(
    "archive_omissions",
    metadata,
    Column("round_id", ForeignKey("rounds.id"), primary_key=True),
    Column("kind", Text, primary_key=True),
    Column("source", Text, primary_key=True),
    Column("reason", Text),
    Column("batch_id", ForeignKey("import_batches.id")),
)
