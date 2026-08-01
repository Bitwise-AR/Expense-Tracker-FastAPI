from datetime import date as Date
from typing import Generic, TypeVar
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, field_validator


DataT = TypeVar("DataT")


class ExpenseCreate(BaseModel):
    title: str = Field(
        ...,
        min_length=1,
        examples=["Lunch"],
        description="Human-readable expense title.",
    )
    amount: float = Field(
        ...,
        gt=0,
        examples=[250.50],
        description="Expense amount. Must be greater than zero.",
    )
    category: str = Field(
        ...,
        min_length=1,
        examples=["Food"],
        description="Expense category, such as Food, Travel, or Utilities.",
    )
    date: Date = Field(
        ...,
        examples=["2026-07-29"],
        description="Expense date in ISO-8601 format: YYYY-MM-DD.",
    )

    @field_validator("title", "category")
    @classmethod
    def must_not_be_blank(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("must not be blank")
        return cleaned


class ExpenseRead(BaseModel):
    id: UUID = Field(..., examples=["22bd6e30-23fc-45e4-b2bf-b935d18fa2f1"])
    title: str = Field(..., examples=["Lunch"])
    amount: float = Field(..., examples=[250.50])
    category: str = Field(..., examples=["Food"])
    date: Date = Field(..., examples=["2026-07-29"])

    model_config = ConfigDict(from_attributes=True)


class TotalRead(BaseModel):
    total: float = Field(..., examples=[4500])


class CategoryTotalRead(TotalRead):
    category: str = Field(..., examples=["Food"])


class ApiResponse(BaseModel, Generic[DataT]):
    success: bool = Field(..., examples=[True])
    data: DataT


class ErrorResponse(BaseModel):
    success: bool = Field(False, examples=[False])
    message: str = Field(..., examples=["Expense not found"])
