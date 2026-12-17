from app.modules.catalog.fields import Input, Name


class DriversPatch(Input):
    name: Name | None = None
    nationality: Name | None = None
