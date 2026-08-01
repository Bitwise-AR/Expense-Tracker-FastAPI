from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError

from src.exceptions import (
    ExpenseTrackerError,
    app_exception_handler,
    unhandled_exception_handler,
    validation_exception_handler,
)
from src.routes import router


app = FastAPI(
    title="Smart Expense Tracker API",
    description="A JSON-backed REST API for tracking and summarizing expenses.",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

app.include_router(router)
app.add_exception_handler(ExpenseTrackerError, app_exception_handler)
app.add_exception_handler(RequestValidationError, validation_exception_handler)
app.add_exception_handler(Exception, unhandled_exception_handler)
