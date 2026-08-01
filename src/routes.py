from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, Query, Response, status

from src.config import EXPENSES_FILE
from src.schemas import (
    ApiResponse,
    CategoryTotalRead,
    ErrorResponse,
    ExpenseCreate,
    ExpenseRead,
    TotalRead,
)
from src.services import ExpenseService
from src.storage import JsonExpenseStorage


router = APIRouter(prefix="/expenses", tags=["Expenses"])


def get_storage() -> JsonExpenseStorage:
    return JsonExpenseStorage(EXPENSES_FILE)


def get_expense_service(
    storage: Annotated[JsonExpenseStorage, Depends(get_storage)],
) -> ExpenseService:
    return ExpenseService(storage)


@router.post(
    "",
    status_code=status.HTTP_201_CREATED,
    response_model=ApiResponse[ExpenseRead],
    summary="Add an expense",
    description="Create a new expense and persist it to local JSON storage.",
    responses={
        422: {"model": ErrorResponse, "description": "Validation error"},
        409: {"model": ErrorResponse, "description": "Generated duplicate ID"},
    },
)
def create_expense(
    payload: ExpenseCreate,
    service: Annotated[ExpenseService, Depends(get_expense_service)],
) -> ApiResponse[ExpenseRead]:
    expense = service.create_expense(payload)
    return ApiResponse(success=True, data=ExpenseRead.model_validate(expense))


@router.get(
    "",
    response_model=ApiResponse[list[ExpenseRead]],
    summary="View all expenses",
    description="Return every expense or filter by category with case-insensitive matching.",
)
def list_expenses(
    service: Annotated[ExpenseService, Depends(get_expense_service)],
    category: Annotated[
        str | None,
        Query(
            description="Optional category filter. Matching is case-insensitive.",
            examples=["Food"],
        ),
    ] = None,
) -> ApiResponse[list[ExpenseRead]]:
    expenses = (
        service.filter_by_category(category) if category else service.list_expenses()
    )
    return ApiResponse(
        success=True,
        data=[ExpenseRead.model_validate(expense) for expense in expenses],
    )


@router.get(
    "/total",
    response_model=ApiResponse[TotalRead | CategoryTotalRead],
    summary="Calculate total expenses",
    description="Calculate the overall total or a category-specific total.",
)
def calculate_total(
    service: Annotated[ExpenseService, Depends(get_expense_service)],
    category: Annotated[
        str | None,
        Query(
            description="Optional category for category-specific totals.",
            examples=["Food"],
        ),
    ] = None,
) -> ApiResponse[TotalRead | CategoryTotalRead]:
    if category:
        return ApiResponse(
            success=True,
            data=CategoryTotalRead(
                category=category,
                total=service.calculate_total_by_category(category),
            ),
        )

    return ApiResponse(success=True, data=TotalRead(total=service.calculate_total()))


@router.delete(
    "/{expense_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete an expense",
    description="Delete an expense by UUID.",
    responses={
        204: {"description": "Expense deleted"},
        404: {"model": ErrorResponse, "description": "Expense not found"},
        422: {"model": ErrorResponse, "description": "Invalid UUID"},
    },
)
def delete_expense(
    expense_id: UUID,
    service: Annotated[ExpenseService, Depends(get_expense_service)],
) -> Response:
    service.delete_expense(expense_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
