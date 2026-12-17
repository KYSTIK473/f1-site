from sqlalchemy import Column, DateTime, Integer, Table, Text, Uuid
from sqlalchemy.dialects.postgresql import JSONB

from .base import metadata

quiz_questions = Table(
    "quiz_questions",
    metadata,
    Column("id", Uuid, primary_key=True),
    Column("created_at", DateTime(timezone=True)),
    Column("question", Text),
    Column("options", JSONB),
    Column("correct_driver_id", Integer),
    Column("explanation", Text),
    Column("answer", Integer),
)
