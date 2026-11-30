"""Test suite: unit, module, file, exception, boundary and integration tests.
Run:  python -m unittest discover -s tests -v
"""
import os, sys, json, tempfile, unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src"))

import student_manager as sm
import file_handler as fh
from exceptions import *
from validators import *


def make_db():
    db = {}
    sm.add_student(db, 1, "asha rao", [90, 85, 95, 100, 80], 100, 92)
    sm.add_student(db, 2, "ravi kumar", [35, 60, 70, 55, 45], 100, 70)
    return db


class UnitTests(unittest.TestCase):                      # UT-01..
    def test_grade_bands(self):
        for avg, g in [(95, "A+"), (85, "A"), (75, "B"), (65, "C"),
                       (55, "D"), (45, "E"), (30, "F")]:
            self.assertEqual(sm.calculate_grade(avg), g)

    def test_average_and_total(self):
        rec = make_db()[1]
        self.assertEqual(sm.calculate_total(rec), 450)
        self.assertEqual(sm.calculate_average(rec), 90.0)

    def test_attendance_percentage(self):
        self.assertEqual(sm.calculate_attendance(make_db()[2]), 70.0)

    def test_name_is_title_cased(self):
        self.assertEqual(make_db()[1]["name"], "Asha Rao")

    def test_pass_fail(self):
        db = make_db()
        self.assertTrue(sm.is_pass(db[1]))
        self.assertFalse(sm.is_pass(db[2]))      # 35 in Maths

    def test_extremes(self):
        best, weak = sm.subject_extremes(make_db()[1])
        self.assertEqual(best, ("Computer", 100.0))
        self.assertEqual(weak, ("History", 80.0))


class ModuleTests(unittest.TestCase):                    # MT-01..
    def test_add_search_update_delete(self):
        db = make_db()
        self.assertEqual(sm.search_student(db, "ravi")[0][0], 2)
        self.assertEqual(sm.search_student(db, "1")[0][1]["name"], "Asha Rao")
        sm.update_student(db, 2, subject="maths", marks=80)
        self.assertEqual(db[2]["marks"]["Maths"], 80.0)
        sm.update_student(db, 2, name="Ravi K")
        self.assertEqual(db[2]["name"], "Ravi K")
        sm.update_student(db, 2, attended=90)
        self.assertEqual(db[2]["attendance"]["attended"], 90)
        sm.delete_student(db, 2)
        self.assertNotIn(2, db)

    def test_ranking_and_stats(self):
        db = make_db()
        ranks = sm.rank_students(db)
        self.assertEqual([r[1] for r in ranks], [1, 2])
        st = sm.class_statistics(db)
        self.assertEqual(st["count"], 2)
        self.assertEqual(st["topper"][0], 1)
        self.assertEqual(st["pass_count"], 1)
        self.assertEqual(st["low_attendance"], [2])
        self.assertIsNone(sm.class_statistics({}))

    def test_report_text(self):
        db = make_db()
        txt = sm.generate_report(1, db[1])
        for piece in ["Asha Rao", "Grade      : A+", "PASS", "92.00%"]:
            self.assertIn(piece, txt)
        self.assertIn("shortage", sm.generate_report(2, db[2]))
        self.assertIn("CLASS SUMMARY", sm.generate_class_report(db))


class ExceptionTests(unittest.TestCase):                 # ET-01..
    def test_invalid_marks(self):
        for bad in ["abc", -1, 101, "", None]:
            with self.assertRaises(InvalidMarksError):
                validate_marks(bad)

    def test_invalid_roll(self):
        for bad in ["x", "", 0, -5, "3.5", None]:
            with self.assertRaises(InvalidRollNumberError):
                validate_roll(bad)

    def test_missing_student(self):
        db = make_db()
        with self.assertRaises(StudentNotFoundError): sm.search_student(db, "zzz")
        with self.assertRaises(StudentNotFoundError): sm.search_student(db, "")
        with self.assertRaises(StudentNotFoundError): sm.delete_student(db, 99)
        with self.assertRaises(StudentNotFoundError): sm.update_student(db, 99, name="A")
        with self.assertRaises(StudentNotFoundError): sm.get_student(db, 99)

    def test_duplicate_and_bad_inputs(self):
        db = make_db()
        with self.assertRaises(DuplicateStudentError):
            sm.add_student(db, 1, "X", [50] * 5, 10, 5)
        with self.assertRaises(InvalidMarksError):
            sm.add_student(db, 3, "X", [50] * 4, 10, 5)      # wrong count
        with self.assertRaises(InvalidMarksError):
            sm.update_student(db, 1, subject="Art", marks=50)
        with self.assertRaises(ValueError):
            validate_name("   ")
        with self.assertRaises(ValueError):
            validate_name("1234")
        self.assertNotIn(3, db)                              # nothing half-added

    def test_invalid_attendance(self):
        for t, a in [(10, 11), (0, 0), (10, -1), ("a", 1)]:
            with self.assertRaises(InvalidAttendanceError):
                validate_attendance(t, a)


class BoundaryTests(unittest.TestCase):                  # BT-01..
    def test_marks_limits(self):
        self.assertEqual(validate_marks(0), 0.0)
        self.assertEqual(validate_marks(100), 100.0)
        self.assertEqual(validate_marks("99.99"), 99.99)
        with self.assertRaises(InvalidMarksError): validate_marks(-0.01)
        with self.assertRaises(InvalidMarksError): validate_marks(100.01)

    def test_grade_boundaries(self):
        for avg, g in [(90, "A+"), (89.99, "A"), (80, "A"), (79.99, "B"),
                       (70, "B"), (60, "C"), (50, "D"), (40, "E"),
                       (39.99, "F"), (0, "F"), (100, "A+")]:
            self.assertEqual(sm.calculate_grade(avg), g, avg)

    def test_pass_mark_boundary(self):
        db = {}
        sm.add_student(db, 1, "A", [40] * 5, 10, 10)
        sm.add_student(db, 2, "B", [39.9, 100, 100, 100, 100], 10, 10)
        self.assertTrue(sm.is_pass(db[1]))
        self.assertFalse(sm.is_pass(db[2]))

    def test_attendance_boundary(self):
        self.assertEqual(validate_attendance(10, 10), (10, 10))
        self.assertEqual(validate_attendance(10, 0), (10, 0))
        db = {}
        sm.add_student(db, 1, "A", [50] * 5, 100, 75)       # exactly 75% -> OK
        self.assertEqual(sm.class_statistics(db)["low_attendance"], [])

    def test_roll_boundary(self):
        self.assertEqual(validate_roll(1), 1)
        with self.assertRaises(InvalidRollNumberError): validate_roll(0)


class FileTests(unittest.TestCase):                      # FT-01..
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.path = os.path.join(self.tmp.name, "data", "students.json")

    def tearDown(self):
        self.tmp.cleanup()

    def test_save_creates_folder_and_load_roundtrip(self):
        db = make_db()
        self.assertTrue(fh.save_data(db, self.path))
        loaded = fh.load_data(self.path)
        self.assertEqual(loaded, db)
        self.assertIsInstance(list(loaded)[0], int)          # keys restored to int

    def test_missing_file_returns_empty(self):
        self.assertEqual(fh.load_data(os.path.join(self.tmp.name, "nope.json")), {})

    def test_corrupt_file_is_backed_up(self):
        os.makedirs(os.path.dirname(self.path))
        with open(self.path, "w") as f: f.write("{not valid json")
        self.assertEqual(fh.load_data(self.path), {})
        self.assertTrue(os.path.exists(self.path + ".corrupt"))

    def test_empty_file_returns_empty(self):
        os.makedirs(os.path.dirname(self.path))
        open(self.path, "w").close()
        self.assertEqual(fh.load_data(self.path), {})

    def test_update_persists(self):
        db = make_db(); fh.save_data(db, self.path)
        db = fh.load_data(self.path)
        sm.update_student(db, 1, subject="Maths", marks=50)
        fh.save_data(db, self.path)
        self.assertEqual(fh.load_data(self.path)[1]["marks"]["Maths"], 50.0)

    def test_append_log(self):
        log = os.path.join(self.tmp.name, "log.txt")
        fh.log_activity("ADD roll=1", log); fh.log_activity("ADD roll=2", log)
        with open(log) as f: lines = f.read().splitlines()
        self.assertEqual(len(lines), 2)
        self.assertTrue(lines[0].endswith("ADD roll=1"))

    def test_report_card_and_csv(self):
        db = make_db()
        p = fh.save_report_card(1, sm.generate_report(1, db[1]), self.tmp.name)
        self.assertTrue(os.path.exists(p))
        c = fh.export_marks_csv(db, SUBJECTS, os.path.join(self.tmp.name, "x.csv"))
        with open(c) as f: rows = f.read().splitlines()
        self.assertEqual(len(rows), 3)
        self.assertTrue(rows[0].startswith("Roll,Name,Maths"))

    def test_unwritable_path_does_not_crash(self):
        self.assertFalse(fh.save_data(make_db(), "/proc/forbidden/students.json"))


class IntegrationTests(unittest.TestCase):               # IT-01..
    def test_full_workflow_with_restart(self):
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "s.json")
            db = fh.load_data(path)                      # first run: no file
            self.assertEqual(db, {})
            sm.add_student(db, 10, "meera nair", [88, 92, 79, 95, 85], 120, 110)
            sm.add_student(db, 11, "john d", [45, 50, 38, 60, 70], 120, 80)
            fh.save_data(db, path)
            db2 = fh.load_data(path)                     # simulated restart
            self.assertEqual(len(db2), 2)
            sm.update_student(db2, 11, subject="English", marks=62)
            sm.delete_student(db2, 10)
            fh.save_data(db2, path)
            db3 = fh.load_data(path)
            self.assertEqual(list(db3), [11])
            self.assertTrue(sm.is_pass(db3[11]))
            self.assertIn("John D", sm.generate_report(11, db3[11]))

    def test_errors_do_not_corrupt_state(self):
        db = make_db(); before = json.dumps(db, sort_keys=True)
        for call in (lambda: sm.add_student(db, 5, "Z", [101] * 5, 10, 5),
                     lambda: sm.add_student(db, 1, "Dup", [50] * 5, 10, 5),
                     lambda: sm.update_student(db, 1, subject="Maths", marks=-4),
                     lambda: sm.delete_student(db, 77)):
            with self.assertRaises(StudentSystemError): call()
        self.assertEqual(json.dumps(db, sort_keys=True), before)


if __name__ == "__main__":
    unittest.main(verbosity=2)
