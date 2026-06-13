import csv
import json
from pathlib import Path

from src.db.backend.errors import (
    TableValueError,
    TableIncorrectJsonError,
    TableFileError,
)
from src.db.backend.base import BaseStudentDB, StudentRecord


class StudentDB(BaseStudentDB):

    def __init__(self) -> None:
        self._students: list[StudentRecord] = []

    def add(self, student_id: int, first_name: str, second_name: str,
            age: int, sex: str) -> StudentRecord:
        if age < 0:
            raise TableValueError("Поле age не может быть отрицательным.")
        if any(rec[0] == student_id for rec in self._students):
            raise TableValueError(f"Запись с id={student_id} уже существует.")
        if (first_name is None or second_name is None
                or first_name.strip() == "" or second_name.strip() == ""):
            raise TableValueError('поля не могут быть пустыми')

        new_rec: StudentRecord = (
            student_id,
            first_name.strip(),
            second_name.strip(),
            age,
            sex.strip(),
        )
        self._students.append(new_rec)
        return new_rec

    def select(self,
               student_id: int | None = None,
               first_name: str | None = None,
               second_name: str | None = None,
               age: int | None = None,
               sex: str | None = None,
               ) -> list[StudentRecord]:
        if all(p is None for p in (student_id, first_name, second_name, age, sex)):
            return self._students.copy()

        result: list[StudentRecord] = []
        for rec in self._students:
            if student_id is not None and rec[0] != student_id:
                continue
            if first_name is not None and rec[1] != first_name:
                continue
            if second_name is not None and rec[2] != second_name:
                continue
            if age is not None and rec[3] != age:
                continue
            if sex is not None and rec[4] != sex:
                continue
            result.append(rec)
        return result

    def update(self,
               student_id: int | None = None,
               first_name: str | None = None,
               second_name: str | None = None,
               age: int | None = None,
               sex: str | None = None,
               new_first_name: str | None = None,
               new_second_name: str | None = None,
               new_age: int | None = None,
               new_sex: str | None = None,
               ) -> list[StudentRecord]:
        updated = []

        for i, rec in enumerate(self._students):
            if student_id is not None and rec[0] != student_id:
                continue
            if first_name is not None and rec[1] != first_name:
                continue
            if second_name is not None and rec[2] != second_name:
                continue
            if age is not None and rec[3] != age:
                continue
            if sex is not None and rec[4] != sex:
                continue

            if new_age is not None:
                if new_age < 0:
                    raise TableValueError('Возраст не может быть отрицательным')

            new_rec = (
                rec[0],
                new_first_name if new_first_name is not None else rec[1],
                new_second_name if new_second_name is not None else rec[2],
                new_age if new_age is not None else rec[3],
                new_sex if new_sex is not None else rec[4],
            )
            self._students[i] = new_rec
            updated.append(new_rec)

        if not updated:
            raise TableValueError("Нет записей, соответствующих фильтру.")
        return updated

    def delete(self,
               student_id: int | None = None,
               first_name: str | None = None,
               second_name: str | None = None,
               age: int | None = None,
               sex: str | None = None,
               ) -> list[StudentRecord] | None:

        if all([col is None for col in (student_id, first_name, second_name, age, sex)]):
            return None

        deleted = []
        i = 0
        while i < len(self._students):
            rec = self._students[i]
            if student_id is not None and rec[0] != student_id:
                i += 1
                continue
            if first_name is not None and rec[1] != first_name:
                i += 1
                continue
            if second_name is not None and rec[2] != second_name:
                i += 1
                continue
            if age is not None and rec[3] != age:
                i += 1
                continue
            if sex is not None and rec[4] != sex:
                i += 1
                continue

            deleted.append(self._students.pop(i))
        if not deleted:
            raise TableValueError("Нет записей, соответствующих фильтру.")
        return deleted

    def get_header(self):
        return ['student_id', 'first_name', 'second_name', 'age', 'sex']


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
        except Exception as e:
            raise TableFileError(f"Непредвиденная ошибка при сохранении: {e}")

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
            if data["header"] != expected_header:
                raise TableIncorrectJsonError(
                    f"Несоответствие заголовков. Ожидался: {expected_header}, получен: {data['header']}"
                )

            for i, record in enumerate(data["data"]):
                student_id, first_name, second_name, age, sex = record

                if not isinstance(student_id, int):
                    raise TableIncorrectJsonError(f"Запись {i}: student_id должен быть целым числом")
                if not isinstance(first_name, str) or not first_name:
                    raise TableIncorrectJsonError(f"Запись {i}: first_name не может быть пустым")
                if not isinstance(second_name, str) or not second_name:
                    raise TableIncorrectJsonError(f"Запись {i}: second_name не может быть пустым")
                if not isinstance(age, int):
                    raise TableIncorrectJsonError(f"Запись {i}: age должен быть целым числом")
                if age < 0:
                    raise TableIncorrectJsonError(f"Запись {i}: age не может быть отрицательным")
                if not isinstance(sex, int) or not sex:
                    raise TableIncorrectJsonError(f"Запись {i}: sex не может быть пустым")

            for record in data["data"]:
                self.table.add(*record)

        except json.JSONDecodeError as e:
            raise TableIncorrectJsonError(f"Ошибка парсинга JSON файла: {e}")
        except (IOError, OSError) as e:
            raise TableFileError(f"Ошибка при чтении файла {self.path}: {e}")
        except Exception as e:
            raise TableFileError(f"Непредвиденная ошибка при загрузке: {e}")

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