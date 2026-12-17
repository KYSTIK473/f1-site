from pydantic import BaseModel, ConfigDict

from ..values import Values


class Correction(BaseModel):
    model_config = ConfigDict(extra="forbid")
    values: Values
