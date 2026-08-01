from uuid import UUID

from src.exceptions import DuplicateExpenseIdError, ExpenseNotFoundError
from src.models import Expense
from src.schemas import ExpenseCreate
from src.storage import JsonExpenseStorage
from src.utils import generate_expense_id, normalize_category


class ExpenseService:
    def __init__(self, storage: JsonExpenseStorage) -> None:
        self.storage = storage

    def create_expense(self, expense_data: ExpenseCreate) -> Expense:
        expenses = self.storage.read_all()
        existing_ids = {expense.id for expense in expenses}
        expense_id = self._generate_unique_id(existing_ids)

        expense = Expense(id=expense_id, **expense_data.model_dump())
        expenses.append(expense)
        self.storage.save_all(expenses)
        return expense

    def list_expenses(self) -> list[Expense]:
        return self.storage.read_all()

    def filter_by_category(self, category: str) -> list[Expense]:
        normalized = normalize_category(category)
        return [
            expense
            for expense in self.storage.read_all()
            if normalize_category(expense.category) == normalized
        ]

    def calculate_total(self) -> float:
        return self._sum_amounts(self.storage.read_all())

    def calculate_total_by_category(self, category: str) -> float:
        return self._sum_amounts(self.filter_by_category(category))

    def delete_expense(self, expense_id: UUID) -> None:
        expenses = self.storage.read_all()
        remaining_expenses = [
            expense for expense in expenses if expense.id != expense_id
        ]

        if len(remaining_expenses) == len(expenses):
            raise ExpenseNotFoundError("Expense not found")

        self.storage.save_all(remaining_expenses)

    @staticmethod
    def _generate_unique_id(existing_ids: set[UUID]) -> UUID:
        for _ in range(5):
            expense_id = generate_expense_id()
            if expense_id not in existing_ids:
                return expense_id
        raise DuplicateExpenseIdError("Could not generate a unique expense ID")

    @staticmethod
    def _sum_amounts(expenses: list[Expense]) -> float:
        return round(sum(expense.amount for expense in expenses), 2)
