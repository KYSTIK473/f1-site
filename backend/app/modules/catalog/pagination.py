from dataclasses import dataclass
from typing import Annotated, Literal

from pydantic import Field


@dataclass
class PageQuery:
    q: Annotated[str, Field(max_length=200)] = ""
    limit: Annotated[int, Field(ge=1, le=200)] = 50
    offset: Annotated[int, Field(ge=0)] = 0
    sort: str | None = None
    order: Literal["asc", "desc"] = "asc"
    season_id: int | None = None
    round_id: int | None = None
