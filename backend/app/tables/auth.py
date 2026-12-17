from sqlalchemy import Column, DateTime, ForeignKey, Integer, Table, Text

from .base import metadata

admin_users = Table(
    "admin_users",
    metadata,
    Column("id", Integer, primary_key=True),
    Column("username", Text),
    Column("password_hash", Text),
    Column("role", Text),
)

admin_sessions = Table(
    "admin_sessions",
    metadata,
    Column("token_hash", Text, primary_key=True),
    Column("user_id", ForeignKey("admin_users.id")),
    Column("csrf_token", Text),
    Column("expires_at", DateTime(timezone=True)),
)
