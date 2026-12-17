from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

from app.errors import InvalidInput


class Values(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    grid: int | None = Field(None, ge=0)
    position: int | None = Field(None, ge=1)
    status: Literal["finished", "classified", "unclassified", "dnf", "dns", "dsq"] | None = None
    fastest_lap: bool | None = None
    q1_ms: int | None = Field(None, gt=0)
    q2_ms: int | None = Field(None, gt=0)
    q3_ms: int | None = Field(None, gt=0)

    def as_patch(self) -> dict:
        fields = self.model_dump(exclude_unset=True)
        if not fields:
            raise InvalidInput("Укажите поля протокола")
        return fields
