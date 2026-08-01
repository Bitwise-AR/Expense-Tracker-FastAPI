from uuid import UUID, uuid4


def generate_expense_id() -> UUID:
    return uuid4()


def normalize_category(category: str) -> str:
    return category.strip().casefold()
