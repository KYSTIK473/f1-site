from typing import Literal

from pydantic import BaseModel


class Resolution(BaseModel):
    decision: Literal["keep", "accept"]
