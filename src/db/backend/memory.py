import csv
import json
from pathlib import Path

type StudentRecord = tuple[int, str, str, int, str]

class StudentDB:

    def __init__(self) -> None:
        self._students: list[StudentRecord] = []

    def add(self, student_id: int, first_name: str, second_name: str,
            age: int, sex: str) -> StudentRecord:
        if age < 0:
            raise ValueError("Поле age не может быть отрицательным.")
        if any(rec[0] == student_id for rec in self._students):
            raise ValueError(f"Запись с id={student_id} уже существует.")
        if first_name.strip() in [None, ''] or second_name.strip() in [None, '']:
            raise ValueError('поля не могут быть пустыми')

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
            raise ValueError("Нет записей, соответствующих фильтру.")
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
            raise ValueError("Нет записей, соответствующих фильтру.")
        return deleted


class StudentDBJSON(StudentDB):
    def __init__(self, filename: str = "students.json") -> None:
        super().__init__()
        self._filepath = Path(filename)
        self._load_from_file()

    def _load_from_file(self) -> None:
        if self._filepath.exists():
            try:
                with open(self._filepath, 'r', encoding='utf-8') as f:
                    data = json.load(f)

                self._students.clear()

                for record in data.get("students", []):
                    student: StudentRecord = (
                        record[0],
                        record[1],
                        record[2],
                        record[3],
                        record[4],
                    )
                    self._students.append(student)

            except (json.JSONDecodeError, FileNotFoundError) as e:
                self._students = []
                raise Exception(f"Ошибка при чтении JSON файла: {e}\nНачинаем с пустой базы данных.")
            except (TypeError, ValueError, IndexError) as e:
                self._students = []
                raise Exception(f"Ошибка при разборе данных: {e}\nНачинаем с пустой базы данных.")

    def _save_if_needed(self) -> None:
        data = {
            "students": [
                list(student) for student in self._students]

        }

        self._filepath.parent.mkdir(parents=True, exist_ok=True)

        with open(self._filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

    def add(self, *ar, **kw):
        data = super().add(*ar, **kw)
        self._save_if_needed()
        return data

    def update(self, *ar, **kw):
        data = super().update(*ar, **kw)
        self._save_if_needed()
        return data

    def delete(self, *ar, **kw):
        data = super().delete(*ar, **kw)
        self._save_if_needed()
        return data



class StudentDBCSV(StudentDB):
    def __init__(self, filename: str = "students.csv") -> None:
        super().__init__()
        self._filepath = Path(filename)
        self._load_from_file()

    def _load_from_file(self) -> None:
        if self._filepath.exists():
            try:
                with open(self._filepath, 'r', encoding='utf-8', newline='') as f:
                    reader = csv.reader(f)

                    header = next(reader, None)
                    if header is None:
                        print("CSV файл пуст. Начинаем с пустой базы данных.")
                        return

                    self._students.clear()

                    for row in reader:
                        if len(row) >= 5:
                            student: StudentRecord = (
                                int(row[0]),
                                row[1].strip(),
                                row[2].strip(),
                                int(row[3]),
                                row[4].strip(),
                            )
                            self._students.append(student)

            except (ValueError, csv.Error) as e:
                print(f"Ошибка при чтении CSV файла: {e}")
                print("Начинаем с пустой базы данных.")
                self._students = []

    def _save_if_needed(self) -> None:
        self._filepath.parent.mkdir(parents=True, exist_ok=True)

        with open(self._filepath, 'w', encoding='utf-8', newline='') as f:
            writer = csv.writer(f)

            writer.writerow(['student_id', 'first_name', 'second_name', 'age', 'sex'])

            for student in self._students:
                writer.writerow(student)

    def add(self, *ar, **kw):
        data = super().add(*ar, **kw)
        self._save_if_needed()
        return data

    def update(self, *ar, **kw):
        data = super().update(*ar, **kw)
        self._save_if_needed()
        return data

    def delete(self, *ar, **kw):
        data = super().delete(*ar, **kw)
        self._save_if_needed()
        return data

