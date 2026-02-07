from pydantic import BaseModel
from typing import List

class Field(BaseModel):
    row: str
    column: str
    value: float
    document: str
    article: str
    page: int

class OutputSchema(BaseModel):
    template: str
    fields: List[Field]