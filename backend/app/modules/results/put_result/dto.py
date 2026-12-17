from pydantic import BaseModel, ConfigDict, Field

from ..values import Values


class Result(BaseModel):
    model_config = ConfigDict(extra="forbid")
    values: Values
    driver_id: int = Field(gt=0)
    entry_id: int = Field(gt=0)
