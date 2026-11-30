# Student Record and Academic Management System - Version 3

A modular, menu-driven Python application that stores student records permanently
and handles errors without crashing. Uses only the Python standard library (3.8+).

## Features
- Add, search (roll number or partial name), update and delete students
- Marks in 5 subjects, total, average, grade (A+ to F), pass/fail, attendance %
- Individual report cards and class report with ranking and statistics
- Permanent storage in `data/students.json`, auto-saved after every change
- Append-only activity log, report cards in `reports/`, CSV export
- Graceful handling of invalid marks, missing students, wrong roll numbers,
  missing/corrupt files and invalid menu choices

## Run
```
python src/main.py
```
## Test
```
python -m unittest discover -s tests -v      # 29 tests
```
## Folder structure
```
src/          main.py, student_manager.py, file_handler.py, validators.py, exceptions.py
data/         students.json (records), activity_log.txt
reports/      report_<roll>.txt, marks_export.csv
docs/         Project_Documentation.docx, flowcharts/ (PNG + Graphviz source)
screenshots/  console screenshots
tests/        test_system.py, demo_runner.py
```
## Grading rules
| Average | Grade | | Average | Grade |
|---|---|---|---|---|
| >= 90 | A+ | | >= 60 | C |
| >= 80 | A  | | >= 50 | D |
| >= 70 | B  | | >= 40 | E (below 40: F) |

A student passes only when every subject is at least 40. Attendance below 75% is flagged.

## Documentation
See `docs/Project_Documentation.docx`: functional design, algorithms, flowcharts,
pseudocode, function library, file handling, exception report, testing report, user guide.
