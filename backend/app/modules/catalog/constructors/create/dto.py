from app.modules.catalog.fields import Input, Name, Positive


class ConstructorsCreate(Input):
    name: Name
    predecessor_id: Positive | None = None
