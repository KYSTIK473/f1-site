from app.modules.catalog.fields import Input, Name, Positive


class SeasonsPatch(Input):
    year: Positive | None = None
    name: Name | None = None
    rule_id: Positive | None = None
