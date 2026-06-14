from pathlib import Path

import json

from src.db.backend.base import BaseStudentDB
from src.db.backend.errors import TableFileError, TableIncorrectJsonError
from src.db.backend.memory import StudentDB


class StudentDBJSON(BaseStudentDB):
    def __init__(self, path: str):
        self.table = StudentDB()
        self.path = Path(path)

        self._load()

    def _save(self):
        try:
            data = {
                "header": self.table.get_header(),
                "data": self.table.select()
            }

            with open(self.path, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)

        except (IOError, OSError) as e:
            raise TableFileError(f"Ошибка при сохранении файла {self.path}: {e}")

    def _load(self):
        try:
            if not self.path.exists():
                self._save()
                return

            if self.path.stat().st_size == 0:
                self._save()
                return

            with open(self.path, 'r', encoding='utf-8') as f:
                data = json.load(f)

            if not isinstance(data, dict) or "header" not in data or "data" not in data:
                raise TableIncorrectJsonError("Некорректная структура JSON файла")

            expected_header = self.table.get_header()
            if not isinstance(data['header'], list) or data["header"] != expected_header:
                raise TableIncorrectJsonError(
                    f"Несоответствие заголовков. Ожидался: {expected_header}, получен: {data['header']}")
        except (json.JSONDecodeError, UnicodeDecodeError) as e:
            raise TableIncorrectJsonError(f"Ошибка парсинга JSON файла: {e}")
        except (IOError, OSError) as e:
            raise TableFileError(f"Ошибка при чтении файла {self.path}: {e}")

    def add(self, *args, **kwargs):
        res = self.table.add(*args, **kwargs)
        self._save()
        return res

    def update(self, *args, **kwargs):
        res = self.table.update(*args, **kwargs)
        self._save()
        return res

    def delete(self, *args, **kwargs):
        res = self.table.delete(*args, **kwargs)
        self._save()
        return res

    def select(self, *args, **kwargs):
        return self.table.select(*args, **kwargs)

    def get_header(self):
        return self.table.get_header()
