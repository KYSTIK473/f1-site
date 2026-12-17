from app.modules.catalog.fields import Input, Name, Positive


class SeasonsCreate(Input):
    year: Positive
    name: Name
    rule_id: Positive
