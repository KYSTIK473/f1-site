from sqlalchemy import BigInteger, Column, DateTime, Integer, Table, Text, column, table

from .base import metadata

report_refresh = Table(
    "report_refresh",
    metadata,
    Column("name", Text, primary_key=True),
    Column("refreshed_at", DateTime(timezone=True)),
)

driver_career = table(
    "driver_career",
    column("driver_id", Integer),
    column("starts", BigInteger),
    column("wins", BigInteger),
    column("podiums", BigInteger),
)
