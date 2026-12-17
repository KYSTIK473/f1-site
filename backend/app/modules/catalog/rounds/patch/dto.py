from datetime import date

from app.modules.catalog.fields import Input, Name, Positive


class RoundsPatch(Input):
    name: Name | None = None
    season_id: Positive | None = None
    circuit_id: Positive | None = None
    number: Positive | None = None
    race_date: date | None = None
