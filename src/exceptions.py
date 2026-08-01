from fastapi import Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette import status


class ExpenseTrackerError(Exception):
    """Base application exception with an HTTP status code."""

    status_code = status.HTTP_400_BAD_REQUEST

    def __init__(self, message: str) -> None:
        self.message = message
        super().__init__(message)


class ExpenseNotFoundError(ExpenseTrackerError):
    status_code = status.HTTP_404_NOT_FOUND


class DuplicateExpenseIdError(ExpenseTrackerError):
    status_code = status.HTTP_409_CONFLICT


async def app_exception_handler(
    request: Request, exc: ExpenseTrackerError
) -> JSONResponse:
    return JSONResponse(
        status_code=exc.status_code,
        content={"success": False, "message": exc.message},
    )


async def validation_exception_handler(
    request: Request, exc: RequestValidationError
) -> JSONResponse:
    errors = exc.errors()
    message = "Invalid request"
    if errors:
        first_error = errors[0]
        location = ".".join(str(part) for part in first_error.get("loc", [])[1:])
        detail = first_error.get("msg", "Invalid value")
        message = f"{location}: {detail}" if location else detail

    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={"success": False, "message": message},
    )


async def unhandled_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={"success": False, "message": "Internal server error"},
    )
