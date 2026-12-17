from app.modules.catalog.fields import Input, Positive


class EntriesPatch(Input):
    season_id: Positive | None = None
    constructor_id: Positive | None = None
