from datetime import date

from app.modules.catalog.fields import Input, Name, Positive


class RoundsCreate(Input):
    name: Name
    season_id: Positive
    circuit_id: Positive
    number: Positive
    race_date: date | None = None
