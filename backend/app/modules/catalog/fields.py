from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, StringConstraints

Name = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=200)]
Positive = Annotated[int, Field(gt=0)]
Kind = Literal["race", "sprint", "qualifying"]


class Input(BaseModel):
    model_config = ConfigDict(extra="forbid")
