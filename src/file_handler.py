"""File handling: permanent storage of records, activity log and report cards."""

import json
import os
from datetime import datetime

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_FILE = os.path.join(BASE_DIR, "data", "students.json")
LOG_FILE = os.path.join(BASE_DIR, "data", "activity_log.txt")
REPORT_DIR = os.path.join(BASE_DIR, "reports")


def save_data(students, filename=DATA_FILE):
    """Write all student records to a JSON file (creates folder/file).

    Returns True on success, False if the file could not be written.
    """
    try:
        os.makedirs(os.path.dirname(filename), exist_ok=True)
        with open(filename, "w", encoding="utf-8") as fh:
            json.dump(students, fh, indent=4)
        return True
    except (OSError, TypeError) as err:
        print(f"[ERROR] Could not save data: {err}")
        return False


def load_data(filename=DATA_FILE):
    """Read student records from JSON.

    Missing file  -> returns empty dict (a new file is created on first save).
    Corrupt file  -> backs the file up and returns an empty dict.
    JSON keys are converted back to int roll numbers.
    """
    try:
        with open(filename, "r", encoding="utf-8") as fh:
            raw = json.load(fh)
        return {int(roll): rec for roll, rec in raw.items()}
    except FileNotFoundError:
        print("[INFO] No saved data found. Starting with an empty database.")
        return {}
    except (json.JSONDecodeError, ValueError, AttributeError):
        backup = filename + ".corrupt"
        try:
            os.replace(filename, backup)
        except OSError:
            pass
        print(f"[WARNING] Data file was corrupted. Backed up to {backup}.")
        return {}
    except OSError as err:
        print(f"[ERROR] Could not read data file: {err}")
        return {}


def log_activity(message, filename=LOG_FILE):
    """Append a time-stamped line to the activity log (append mode)."""
    try:
        os.makedirs(os.path.dirname(filename), exist_ok=True)
        stamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        with open(filename, "a", encoding="utf-8") as fh:
            fh.write(f"{stamp} | {message}\n")
    except OSError:
        pass  # logging must never crash the application


def save_report_card(roll, text, directory=REPORT_DIR):
    """Save a report card as reports/report_<roll>.txt; return the path."""
    os.makedirs(directory, exist_ok=True)
    path = os.path.join(directory, f"report_{roll}.txt")
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(text)
    return path


def export_marks_csv(students, subjects, filename):
    """Export marks and attendance of every student to a CSV file."""
    os.makedirs(os.path.dirname(filename), exist_ok=True)
    with open(filename, "w", encoding="utf-8") as fh:
        fh.write("Roll,Name," + ",".join(subjects) + ",Attendance%\n")
        for roll, rec in sorted(students.items()):
            marks = ",".join(str(rec["marks"].get(s, "")) for s in subjects)
            att = rec["attendance"]
            pct = round(att["attended"] / att["total"] * 100, 2)
            fh.write(f'{roll},"{rec["name"]}",{marks},{pct}\n')
    return filename
