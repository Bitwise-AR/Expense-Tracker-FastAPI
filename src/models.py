from datetime import date as Date
from uuid import UUID

from pydantic import BaseModel, ConfigDict


class Expense(BaseModel):
    id: UUID
    title: str
    amount: float
    category: str
    date: Date

    model_config = ConfigDict(from_attributes=True)
