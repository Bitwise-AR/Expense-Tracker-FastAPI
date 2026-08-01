# AI Usage Notes

## What AI Generated Initially

AI was used to draft the initial FastAPI project structure, including route definitions, Pydantic schemas, the service layer, JSON storage class, centralized exception handlers, tests, and documentation.

## What Was Manually Reviewed

The API contract, validation rules, storage behavior, and test isolation strategy were reviewed against the assignment requirements. Particular attention was paid to keeping business logic out of route handlers and ensuring production data is not touched during tests.

## Improvements Made After Reviewing AI Output

- Added dependency injection for the storage layer so tests can use temporary JSON files.
- Added centralized handling for validation, application, and unexpected errors.
- Implemented atomic writes with a temporary file and backup creation before overwriting existing data.
- Ensured category filtering uses case-insensitive normalization.
- Rounded totals to two decimal places to avoid floating-point display surprises.

## Validation Performed

The test suite covers creating expenses, validation failures, listing expenses, case-insensitive category filtering, overall totals, category totals, successful deletion, missing expense deletion, and invalid UUID handling.

## AI Suggestion Intentionally Rejected

An early design option was to keep expenses in memory and only write to disk during shutdown. That was rejected because it would risk losing data if the process stopped unexpectedly. The final implementation writes changes to disk immediately with an atomic replacement strategy.
