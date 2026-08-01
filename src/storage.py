import json
import os
import shutil
import tempfile
from pathlib import Path
from uuid import UUID

from pydantic import ValidationError

from src.models import Expense


class JsonExpenseStorage:
    def __init__(self, file_path: Path) -> None:
        self.file_path = file_path
        self.backup_path = file_path.with_suffix(f"{file_path.suffix}.bak")
        self._ensure_file()

    def read_all(self) -> list[Expense]:
        self._ensure_file()
        raw_content = self.file_path.read_text(encoding="utf-8").strip()
        if not raw_content:
            return []

        try:
            data = json.loads(raw_content)
        except json.JSONDecodeError:
            return self._restore_from_backup()

        if not isinstance(data, list):
            return self._restore_from_backup()

        try:
            return [Expense.model_validate(item) for item in data]
        except ValidationError:
            return self._restore_from_backup()

    def save_all(self, expenses: list[Expense]) -> None:
        self._ensure_file()
        current_expenses = self.read_all()
        if current_expenses:
            self._write_backup(current_expenses)

        payload = [
            expense.model_dump(mode="json")
            for expense in sorted(expenses, key=lambda expense: expense.date)
        ]
        self._atomic_write(payload)

    def exists(self, expense_id: UUID) -> bool:
        return any(expense.id == expense_id for expense in self.read_all())

    def _ensure_file(self) -> None:
        self.file_path.parent.mkdir(parents=True, exist_ok=True)
        if not self.file_path.exists():
            self.file_path.write_text("[]\n", encoding="utf-8")

    def _restore_from_backup(self) -> list[Expense]:
        if self.backup_path.exists():
            backup_content = self.backup_path.read_text(encoding="utf-8").strip()
            try:
                backup_data = json.loads(backup_content or "[]")
                if isinstance(backup_data, list):
                    restored = [Expense.model_validate(item) for item in backup_data]
                    self._atomic_write(
                        [expense.model_dump(mode="json") for expense in restored]
                    )
                    return restored
            except (json.JSONDecodeError, ValidationError):
                pass

        return []

    def _preserve_corrupted_file(self) -> None:
        if not self.file_path.exists():
            return

        timestamp = datetime.now(timezone.utc).strftime("%Y%m%d%H%M%S")
        corrupt_path = self.file_path.with_suffix(
            f"{self.file_path.suffix}.{timestamp}.corrupt"
        )
        shutil.copy2(self.file_path, corrupt_path)
    def _write_backup(self, expenses: list[Expense]) -> None:
        payload = [expense.model_dump(mode="json") for expense in expenses]
        self.backup_path.write_text(
            json.dumps(payload, indent=2) + "\n",
            encoding="utf-8",
        )

    def _atomic_write(self, payload: list[dict[str, object]]) -> None:
        serialized = json.dumps(payload, indent=2) + "\n"
        fd, temp_name = tempfile.mkstemp(
            prefix=f".{self.file_path.name}.",
            suffix=".tmp",
            dir=self.file_path.parent,
            text=True,
        )

        try:
            with os.fdopen(fd, "w", encoding="utf-8") as temp_file:
                temp_file.write(serialized)
                temp_file.flush()
                os.fsync(temp_file.fileno())
            shutil.move(temp_name, self.file_path)
        finally:
            temp_path = Path(temp_name)
            if temp_path.exists():
                temp_path.unlink()
