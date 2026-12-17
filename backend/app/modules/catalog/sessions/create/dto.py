from app.modules.catalog.fields import Input, Kind, Positive


class SessionsCreate(Input):
    round_id: Positive
    kind: Kind
    full_points: bool | None = True
