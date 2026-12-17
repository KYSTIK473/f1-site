from app.modules.catalog.fields import Input, Positive


class EntriesCreate(Input):
    season_id: Positive
    constructor_id: Positive
