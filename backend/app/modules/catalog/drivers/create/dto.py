from app.modules.catalog.fields import Input, Name


class DriversCreate(Input):
    name: Name
    nationality: Name | None = None
