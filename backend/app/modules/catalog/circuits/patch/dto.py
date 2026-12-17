from app.modules.catalog.fields import Input, Name


class CircuitsPatch(Input):
    name: Name | None = None
    country: Name | None = None
