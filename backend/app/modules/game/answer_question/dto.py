from pydantic import BaseModel


class Answer(BaseModel):
    driver_id: int
