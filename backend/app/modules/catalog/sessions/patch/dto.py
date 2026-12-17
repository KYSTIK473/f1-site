from app.modules.catalog.fields import Input, Kind, Positive


class SessionsPatch(Input):
    round_id: Positive | None = None
    kind: Kind | None = None
    full_points: bool | None = None
