"""Student Record and Academic Management System - Version 3.

Menu-driven console application. Every menu action is wrapped in exception
handling so the program keeps running after any error.
Run:  python src/main.py
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import student_manager as sm
from exceptions import StudentSystemError, InvalidChoiceError
from file_handler import (load_data, save_data, log_activity,
                          save_report_card, export_marks_csv, BASE_DIR)
from validators import SUBJECTS

MENU = """
========== STUDENT RECORD SYSTEM v3 ==========
 1. Add student            6. Class report & ranking
 2. Search student         7. Save report card to file
 3. Update student         8. Export marks to CSV
 4. Delete student         9. View all students
 5. View report card       0. Save & Exit
==============================================="""


def ask(prompt):
    return input(prompt).strip()


def ask_marks_list():
    """Prompt for each subject; re-ask on invalid marks."""
    marks = []
    for sub in SUBJECTS:
        while True:
            value = ask(f"  Marks in {sub} (0-100): ")
            try:
                from validators import validate_marks
                marks.append(validate_marks(value))
                break
            except StudentSystemError as err:
                print(f"  [ERROR] {err}")
    return marks


def do_add(students):
    roll = ask("Roll number: ")
    name = ask("Name: ")
    marks = ask_marks_list()
    total = ask("Total classes held: ")
    attended = ask("Classes attended: ")
    sm.add_student(students, roll, name, marks, total, attended)
    log_activity(f"ADD roll={roll}")
    print("[OK] Student added.")


def do_search(students):
    for roll, rec in sm.search_student(students, ask("Roll number or name: ")):
        print(f"  {roll:<6}{rec['name']:<22}Avg {sm.calculate_average(rec)}%  "
              f"Attendance {sm.calculate_attendance(rec)}%")


def do_update(students):
    roll = ask("Roll number to update: ")
    sm.get_student(students, roll)  # fail early if missing
    print("  1.Name  2.Marks of a subject  3.Attendance")
    opt = ask("  Choose field: ")
    if opt == "1":
        sm.update_student(students, roll, name=ask("  New name: "))
    elif opt == "2":
        sub = ask(f"  Subject ({', '.join(SUBJECTS)}): ")
        sm.update_student(students, roll, subject=sub, marks=ask("  New marks: "))
    elif opt == "3":
        sm.update_student(students, roll, total_classes=ask("  Total classes: "),
                          attended=ask("  Attended: "))
    else:
        raise InvalidChoiceError(f"'{opt}' is not a valid field choice.")
    log_activity(f"UPDATE roll={roll}")
    print("[OK] Record updated.")


def do_delete(students):
    roll = ask("Roll number to delete: ")
    rec = sm.get_student(students, roll)
    if ask(f"Delete {rec['name']}? (y/n): ").lower() == "y":
        sm.delete_student(students, roll)
        log_activity(f"DELETE roll={roll}")
        print("[OK] Student deleted.")
    else:
        print("Cancelled.")


def do_report(students):
    roll = ask("Roll number: ")
    print(sm.generate_report(int(roll), sm.get_student(students, roll)))


def do_save_report(students):
    roll = ask("Roll number: ")
    rec = sm.get_student(students, roll)
    path = save_report_card(int(roll), sm.generate_report(int(roll), rec))
    log_activity(f"REPORT roll={roll}")
    print(f"[OK] Report card saved to {path}")


def do_export(students):
    path = os.path.join(BASE_DIR, "reports", "marks_export.csv")
    print(f"[OK] Exported to {export_marks_csv(students, SUBJECTS, path)}")


def do_view_all(students):
    if not students:
        print("No records yet.")
    for pos, (i, (roll, rec)) in enumerate(enumerate(sorted(students.items())), 1):
        print(f"{pos:>3}. Roll {roll:<6}{rec['name']:<22}"
              f"Avg {sm.calculate_average(rec)}%")


ACTIONS = {"1": do_add, "2": do_search, "3": do_update, "4": do_delete,
           "5": do_report, "7": do_save_report, "9": do_view_all}


def main():
    students = load_data()
    print(f"Loaded {len(students)} student record(s).")
    while True:
        print(MENU)
        try:
            choice = ask("Enter choice: ")
            if choice == "0":
                if save_data(students):
                    print("Data saved. Goodbye!")
                break
            elif choice == "6":
                print(sm.generate_class_report(students))
            elif choice == "8":
                do_export(students)
            elif choice in ACTIONS:
                ACTIONS[choice](students)
                save_data(students)  # auto-save after every change
            else:
                raise InvalidChoiceError(f"'{choice}' is not on the menu (0-9).")
        except StudentSystemError as err:
            print(f"[ERROR] {err}")
        except ValueError as err:
            print(f"[ERROR] Invalid input: {err}")
        except (EOFError, KeyboardInterrupt):
            print("\nInterrupted - saving data and exiting.")
            save_data(students)
            break
        except OSError as err:
            print(f"[ERROR] File problem: {err}")


if __name__ == "__main__":
    main()
