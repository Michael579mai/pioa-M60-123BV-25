from pathlib import Path

from src.db.backend.errors import TableValueError
from src.db.backend.memory import StudentDB, StudentDBJSON


class Tui:
    def __init__(self):
        self.db = None
        self._init_database()

    def _init_database(self) -> None:
        print("\n=== Инициализация базы данных ===")
        print("Выберите формат хранения:")
        print("1. В памяти (без сохранения на диск)")
        print("2. JSON файл (с автоматическим сохранением)")

        while True:
            choice = input("\nВаш выбор (1-2): ").strip()

            if choice == "1":
                self.db = StudentDB()
                print("✓ База данных создана в памяти")
                break

            elif choice == "2":
                filename = input("Имя JSON файла (Enter для 'students.json'): ").strip()
                filename = filename if filename else "students.json"

                # Добавляем расширение .json если его нет
                if not filename.endswith('.json'):
                    filename += '.json'

                try:
                    self.db = StudentDBJSON(filename)
                    print(f"✓ База данных подключена к файлу: {filename}")

                    # Показываем информацию о загруженных данных
                    records = self.db.select()
                    if records:
                        print(f"✓ Загружено записей: {len(records)}")
                    else:
                        print("ℹ Файл пуст или создан новый")
                except Exception as e:
                    print(f"✗ Ошибка при открытии файла: {e}")
                    print("Создаю базу данных в памяти...")
                    self.db = StudentDB()
                break

            else:
                print("✗ Ошибка: выберите 1 или 2")

    def _print_menu(self) -> None:
        """Вывод главного меню"""
        print("\n" + "=" * 50)
        print("=== База данных студентов ===")
        if isinstance(self.db, StudentDBJSON):
            print(f"📁 Файл: {self.db.path.name}")
            print(f"📂 Путь: {self.db.path.absolute()}")
        else:
            print("📁 Режим: в памяти")
        print("=" * 50)
        print("1. Добавить запись")
        print("2. Показать все записи")
        print("3. Найти записи")
        print("4. Обновить записи")
        print("5. Удалить записи")
        print("6. Экспорт в JSON")
        print("0. Выход")
        print("=" * 50)

    def _read_int(self, prompt: str) -> int:
        """Чтение целого числа с проверкой"""
        while True:
            try:
                return int(input(prompt).strip())
            except ValueError:
                print("✗ Ошибка: введите целое число")

    def _read_optional_int(self, prompt: str) -> int | None:
        """Чтение опционального целого числа"""
        while True:
            raw = input(prompt).strip()
            if not raw:
                return None
            try:
                return int(raw)
            except ValueError:
                print("✗ Ошибка: введите целое число или оставьте поле пустым")

    def _print_records(self, records: list) -> None:
        """Красивый вывод записей в табличном формате"""
        if not records:
            print("\nЗаписи не найдены")
            return

        # Заголовок таблицы
        header = f"{'ID':<6} {'Имя':<20} {'Фамилия':<20} {'Возраст':<10} {'Пол':<10}"
        separator = "-" * len(header)

        print(f"\n{separator}")
        print(header)
        print(separator)

        # Данные
        for r in records:
            print(f"{r[0]:<6} {r[1]:<20} {r[2]:<20} {r[3]:<10} {r[4]:<10}")

        print(separator)
        print(f"Всего записей: {len(records)}")

    def _add(self) -> None:
        """Добавление новой записи"""
        print("\n=== Добавление записи ===")

        try:
            sid = self._read_int("ID студента: ")
            fname = input("Имя: ").strip()
            sname = input("Фамилия: ").strip()
            age = self._read_int("Возраст: ")
            sex = input("Пол: ").strip()

            rec = self.db.add(sid, fname, sname, age, sex)
            print(f"\n✓ Запись добавлена: {rec}")

        except TableValueError as e:
            print(f"✗ Ошибка: {e}")

    def _show_all(self) -> None:
        print("\n=== Все записи ===")
        records = self.db.select()
        if records:
            records_sorted = sorted(records, key=lambda x: x[0])
            self._print_records(records_sorted)
        else:
            print("База данных пуста")

    def _find(self) -> None:
        print("\n=== Поиск записей ===")
        print("(оставьте поле пустым чтобы пропустить)")

        sid = self._read_optional_int("ID студента: ")
        fname = input("Имя: ").strip() or None
        sname = input("Фамилия: ").strip() or None
        age = self._read_optional_int("Возраст: ")
        sex = input("Пол: ").strip() or None

        records = self.db.select(
            student_id=sid,
            first_name=fname,
            second_name=sname,
            age=age,
            sex=sex
        )
        self._print_records(records)

    def _update(self) -> None:
        print("\n=== Обновление записей ===")
        print("Шаг 1: Укажите критерии для поиска записей")
        print("(оставьте поле пустым чтобы пропустить)")

        sid = self._read_optional_int("ID студента: ")
        fname = input("Имя: ").strip() or None
        sname = input("Фамилия: ").strip() or None
        age = self._read_optional_int("Возраст: ")
        sex = input("Пол: ").strip() or None

        found = self.db.select(
            student_id=sid,
            first_name=fname,
            second_name=sname,
            age=age,
            sex=sex
        )

        if not found:
            print("\n✗ Записи по заданным критериям не найдены")
            return

        print(f"\nНайдено записей для обновления: {len(found)}")
        self._print_records(found)

        confirm = input("\nПродолжить обновление? (y/n): ").strip().lower()
        if confirm != 'y':
            print("Обновление отменено")
            return

        print("\nШаг 2: Укажите новые значения")
        print("(оставьте поле пустым чтобы не менять)")

        new_fname = input("Новое имя: ").strip() or None
        new_sname = input("Новая фамилия: ").strip() or None
        new_age = self._read_optional_int("Новый возраст: ")
        new_sex = input("Новый пол: ").strip() or None

        try:
            updated = self.db.update(
                student_id=sid,
                first_name=fname,
                second_name=sname,
                age=age,
                sex=sex,
                new_first_name=new_fname,
                new_second_name=new_sname,
                new_age=new_age,
                new_sex=new_sex,
            )
            print(f"\n✓ Обновлено записей: {len(updated)}")
            self._print_records(updated)

        except Exception as e:
            print(f"✗ Ошибка при обновлении: {e}")

    def _delete(self) -> None:
        print("\n=== Удаление записей ===")
        print("Укажите критерии для поиска записей")
        print("(оставьте поле пустым чтобы пропустить)")

        sid = self._read_optional_int("ID студента: ")
        fname = input("Имя: ").strip() or None
        sname = input("Фамилия: ").strip() or None
        age = self._read_optional_int("Возраст: ")
        sex = input("Пол: ").strip() or None

        found = self.db.select(
            student_id=sid,
            first_name=fname,
            second_name=sname,
            age=age,
            sex=sex
        )

        if not found:
            print("\n✗ Записи по заданным критериям не найдены")
            return

        print(f"\nНайдено записей для удаления: {len(found)}")
        self._print_records(found)

        confirm = input("\n⚠ Подтвердите удаление (y/n): ").strip().lower()
        if confirm != 'y':
            print("Удаление отменено")
            return

        try:
            deleted = self.db.delete(
                student_id=sid,
                first_name=fname,
                second_name=sname,
                age=age,
                sex=sex,
            )
            if deleted:
                print(f"\n✓ Удалено записей: {len(deleted)}")
                self._print_records(deleted)

        except Exception as e:
            print(f"✗ Ошибка при удалении: {e}")

    def run(self) -> None:
        print("\n" + "=" * 50)
        print("Система управления базой данных студентов")
        print("=" * 50)

        while True:
            self._print_menu()
            action = input("\nВыберите действие (0-6): ").strip()

            if action == "1":
                self._add()
            elif action == "2":
                self._show_all()
            elif action == "3":
                self._find()
            elif action == "4":
                self._update()
            elif action == "5":
                self._delete()
            elif action == "6":
                self._export_data()
            elif action == "0":
                print("\nДо свидания!")
                break
            else:
                print("✗ Неизвестная команда. Повторите ввод")

            input("\nНажмите Enter для продолжения...")
