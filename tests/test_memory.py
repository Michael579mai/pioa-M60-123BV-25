import json
import unittest
import tempfile
import os
from src.db.backend.errors import TableValueError, TableIncorrectJsonError, TableFileError
from src.db.backend.memory import StudentDB
from src.db.backend.json_file import StudentDBJSON



class TestStudentDB(unittest.TestCase):
    def setUp(self):
        self.db = StudentDB()

    def test_add_valid_student(self):
        rec = self.db.add(1, "Иван", "Иванов", 20, "М")
        self.assertEqual(rec, (1, "Иван", "Иванов", 20, "М"))
        self.assertIn(rec, self.db.select())

    def test_add_duplicate_id_raises(self):
        self.db.add(1, "Иван", "Иванов", 20, "М")
        with self.assertRaises(TableValueError):
            self.db.add(1, "Петр", "Петров", 22, "М")

    def test_add_negative_age_raises(self):
        with self.assertRaises(TableValueError):
            self.db.add(1, "Иван", "Иванов", -5, "М")

    def test_add_empty_first_name_raises(self):
        with self.assertRaises(TableValueError):
            self.db.add(1, "", "Иванов", 20, "М")

    def test_add_whitespace_only_first_name_raises(self):
        with self.assertRaises(TableValueError):
            self.db.add(1, "   ", "Иванов", 20, "М")

    def test_add_none_first_name_raises(self):
        with self.assertRaises(TableValueError):
            self.db.add(1, None, "Иванов", 20, "М")

    def test_add_empty_second_name_raises(self):
        with self.assertRaises(TableValueError):
            self.db.add(1, "Иван", "", 20, "М")

    def test_add_none_second_name_raises(self):
        with self.assertRaises(TableValueError):
            self.db.add(1, "Иван", None, 20, "М")

    def test_add_strips_whitespace_from_names(self):
        rec = self.db.add(1, "  Иван ", " Иванов ", 20, " М ")
        self.assertEqual(rec, (1, "Иван", "Иванов", 20, "М"))

    def test_select_all_when_empty(self):
        self.assertEqual(self.db.select(), [])

    def test_select_all_returns_all_records(self):
        r1 = self.db.add(1, "А", "Б", 20, "М")
        r2 = self.db.add(2, "В", "Г", 21, "Ж")
        result = self.db.select()
        self.assertEqual(len(result), 2)
        self.assertIn(r1, result)
        self.assertIn(r2, result)

    def test_select_by_id(self):
        self.db.add(1, "А", "Б", 20, "М")
        self.db.add(2, "В", "Г", 21, "Ж")
        res = self.db.select(student_id=1)
        self.assertEqual(len(res), 1)
        self.assertEqual(res[0][0], 1)

    def test_select_by_first_name(self):
        self.db.add(1, "Иван", "Иванов", 20, "М")
        self.db.add(2, "Петр", "Петров", 21, "М")
        res = self.db.select(first_name="Иван")
        self.assertEqual(len(res), 1)
        self.assertEqual(res[0][1], "Иван")

    def test_select_by_multiple_filters(self):
        self.db.add(1, "А", "Б", 20, "М")
        self.db.add(2, "А", "В", 20, "Ж")
        res = self.db.select(first_name="А", age=20, sex="Ж")
        self.assertEqual(len(res), 1)
        self.assertEqual(res[0][0], 2)

    def test_select_no_match_returns_empty(self):
        self.db.add(1, "А", "Б", 20, "М")
        self.assertEqual(self.db.select(student_id=999), [])

    def test_update_changes_fields(self):
        self.db.add(1, "А", "Б", 20, "М")
        updated = self.db.update(student_id=1, new_first_name="Нов")
        self.assertEqual(updated, [(1, "Нов", "Б", 20, "М")])
        self.assertEqual(self.db.select()[0][1], "Нов")

    def test_update_multiple_records(self):
        self.db.add(1, "А", "Б", 20, "М")
        self.db.add(2, "А", "В", 20, "Ж")
        updated = self.db.update(first_name="А", new_age=30)
        self.assertEqual(len(updated), 2)
        for rec in self.db.select():
            self.assertEqual(rec[3], 30)

    def test_update_no_match_raises(self):
        self.db.add(1, "А", "Б", 20, "М")
        with self.assertRaises(TableValueError):
            self.db.update(student_id=999, new_first_name="Нов")

    def test_update_negative_new_age_raises(self):
        self.db.add(1, "А", "Б", 20, "М")
        with self.assertRaises(TableValueError):
            self.db.update(student_id=1, new_age=-10)

    def test_update_partial_fields(self):
        self.db.add(1, "А", "Б", 20, "М")
        updated = self.db.update(student_id=1, new_first_name="X", new_sex="Ж")
        self.assertEqual(updated, [(1, "X", "Б", 20, "Ж")])

    def test_delete_by_id(self):
        r = self.db.add(1, "А", "Б", 20, "М")
        deleted = self.db.delete(student_id=1)
        self.assertEqual(deleted, [r])
        self.assertEqual(self.db.select(), [])

    def test_delete_no_filter_returns_none(self):
        self.db.add(1, "А", "Б", 20, "М")
        self.assertIsNone(self.db.delete())

    def test_delete_no_match_raises(self):
        self.db.add(1, "А", "Б", 20, "М")
        with self.assertRaises(TableValueError):
            self.db.delete(student_id=999)

    def test_delete_multiple_records(self):
        self.db.add(1, "А", "Б", 20, "М")
        self.db.add(2, "А", "В", 20, "Ж")
        deleted = self.db.delete(first_name="А")
        self.assertEqual(len(deleted), 2)
        self.assertEqual(self.db.select(), [])

    def test_get_header(self):
        self.assertEqual(
            self.db.get_header(),
            ['student_id', 'first_name', 'second_name', 'age', 'sex']
        )


class TestStudentDBJSON(unittest.TestCase):

    def setUp(self):
        self.temp_file = tempfile.NamedTemporaryFile(delete=False, suffix='.json')
        self.temp_path = self.temp_file.name
        self.temp_file.close()

    def tearDown(self):
        if os.path.exists(self.temp_path):
            os.unlink(self.temp_path)

    def test_create_empty_file(self):
        db = StudentDBJSON(self.temp_path)
        self.assertEqual(db.select(), [])

    def test_add_student(self):
        db = StudentDBJSON(self.temp_path)
        db.add(1, "Иван", "Иванов", 20, '1')
        self.assertEqual(len(db.select()), 1)

    def test_delete_student(self):
        db = StudentDBJSON(self.temp_path)
        db.add(1, "Иван", "Иванов", 20, '1')
        db.delete(1)
        self.assertEqual(db.select(), [])

    def test_load_corrupted_json(self):
        with open(self.temp_path, 'w') as f:
            f.write("{это не json")

        with self.assertRaises(TableIncorrectJsonError):
            StudentDBJSON(self.temp_path)

    def test_load_wrong_structure(self):
        with open(self.temp_path, 'w') as f:
            json.dump({"wrong": "structure"}, f)

        with self.assertRaises(TableIncorrectJsonError):
            StudentDBJSON(self.temp_path)
