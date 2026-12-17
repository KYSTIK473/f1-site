from app.modules.catalog.fields import Input, Name, Positive


class ConstructorsPatch(Input):
    name: Name | None = None
    predecessor_id: Positive | None = None
