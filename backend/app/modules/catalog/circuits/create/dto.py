from app.modules.catalog.fields import Input, Name


class CircuitsCreate(Input):
    name: Name
    country: Name | None = None
