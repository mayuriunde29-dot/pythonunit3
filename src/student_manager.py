"""Core business logic: CRUD operations, calculations and reports.

All functions take the `students` dictionary as a parameter and never call
input(), so each one can be unit tested on its own.

Record structure:
    students[roll] = {
        "name": "Asha Rao",
        "marks": {"Maths": 85.0, ...},
        "attendance": {"total": 100, "attended": 92}
    }
"""

from exceptions import (DuplicateStudentError, StudentNotFoundError,
                        InvalidMarksError)
from validators import (SUBJECTS, validate_roll, validate_marks,
                        validate_name, validate_attendance)

# (minimum average, grade) checked from the highest band downwards
GRADE_BANDS = [(90, "A+"), (80, "A"), (70, "B"), (60, "C"), (50, "D"), (40, "E")]
PASS_MARK = 40
MIN_ATTENDANCE = 75.0


# ---------------------------------------------------------------- CREATE
def add_student(students, roll, name, marks_list, total_classes, attended):
    """Register a new student and return the stored record.

    marks_list must contain one value per subject in SUBJECTS order.
    """
    roll = validate_roll(roll)
    if roll in students:
        raise DuplicateStudentError(f"Roll number {roll} already exists.")
    name = validate_name(name)
    if len(marks_list) != len(SUBJECTS):
        raise InvalidMarksError(f"Exactly {len(SUBJECTS)} marks are required.")
    marks = {sub: validate_marks(m) for sub, m in zip(SUBJECTS, marks_list)}
    total, att = validate_attendance(total_classes, attended)
    students[roll] = {"name": name, "marks": marks,
                      "attendance": {"total": total, "attended": att}}
    return students[roll]


# ------------------------------------------------------------------ READ
def search_student(students, key):
    """Find students by roll number (exact) or name (partial, any case).

    Returns a list of (roll, record) tuples. Raises StudentNotFoundError
    if nothing matches.
    """
    key = str(key).strip()
    if not key:
        raise StudentNotFoundError("Search text is empty.")
    results = []
    if key.isdigit() and int(key) in students:
        results.append((int(key), students[int(key)]))
    else:
        needle = key.lower()
        results = [(r, rec) for r, rec in sorted(students.items())
                   if needle in rec["name"].lower()]
    if not results:
        raise StudentNotFoundError(f"No student found for '{key}'.")
    return results


def get_student(students, roll):
    """Return the record for an exact roll number or raise an error."""
    roll = validate_roll(roll)
    if roll not in students:
        raise StudentNotFoundError(f"Roll number {roll} does not exist.")
    return students[roll]


# ---------------------------------------------------------------- UPDATE
def update_student(students, roll, name=None, subject=None, marks=None,
                   total_classes=None, attended=None):
    """Update any of: name, one subject's marks, attendance. Returns record."""
    rec = get_student(students, roll)
    if name is not None:
        rec["name"] = validate_name(name)
    if subject is not None:
        matches = [s for s in SUBJECTS if s.lower() == str(subject).strip().lower()]
        if not matches:
            raise InvalidMarksError(
                f"Unknown subject '{subject}'. Choose from {', '.join(SUBJECTS)}.")
        rec["marks"][matches[0]] = validate_marks(marks)
    if total_classes is not None or attended is not None:
        t = total_classes if total_classes is not None else rec["attendance"]["total"]
        a = attended if attended is not None else rec["attendance"]["attended"]
        t, a = validate_attendance(t, a)
        rec["attendance"] = {"total": t, "attended": a}
    return rec


# ---------------------------------------------------------------- DELETE
def delete_student(students, roll):
    """Remove a student and return the deleted record."""
    roll = validate_roll(roll)
    if roll not in students:
        raise StudentNotFoundError(f"Roll number {roll} does not exist.")
    return students.pop(roll)


# ---------------------------------------------------------- CALCULATIONS
def calculate_total(record):
    """Sum of all subject marks (uses built-in sum)."""
    return sum(record["marks"].values())


def calculate_average(record):
    """Average of all subject marks, rounded to 2 decimals."""
    marks = record["marks"].values()
    if len(marks) == 0:
        return 0.0
    return round(sum(marks) / len(marks), 2)


def calculate_grade(average):
    """Convert an average (0-100) to a letter grade; below 40 is 'F'."""
    validate_marks(average)
    for limit, grade in GRADE_BANDS:
        if average >= limit:
            return grade
    return "F"


def calculate_attendance(record):
    """Attendance percentage, rounded to 2 decimals."""
    att = record["attendance"]
    return round(att["attended"] / att["total"] * 100, 2)


def is_pass(record):
    """A student passes only if every subject is at least PASS_MARK."""
    return min(record["marks"].values()) >= PASS_MARK


def subject_extremes(record):
    """Return ((best_subject, marks), (weakest_subject, marks))."""
    best = max(record["marks"].items(), key=lambda kv: kv[1])
    weak = min(record["marks"].items(), key=lambda kv: kv[1])
    return best, weak


# --------------------------------------------------------------- RANKING
def rank_students(students):
    """Return list of (rank, roll, name, average) sorted high to low."""
    ordered = sorted(((r, rec["name"], calculate_average(rec))
                      for r, rec in students.items()),
                     key=lambda item: (-item[2], item[0]))
    return [(pos, r, n, avg) for pos, (r, n, avg) in enumerate(ordered, start=1)]


def class_statistics(students):
    """Return a dict of class-level statistics, or None if no students."""
    if not students:
        return None
    avgs = {r: calculate_average(rec) for r, rec in students.items()}
    top = max(avgs, key=avgs.get)
    low = min(avgs, key=avgs.get)
    return {
        "count": len(students),
        "class_average": round(sum(avgs.values()) / len(avgs), 2),
        "topper": (top, students[top]["name"], avgs[top]),
        "lowest": (low, students[low]["name"], avgs[low]),
        "pass_count": sum(1 for rec in students.values() if is_pass(rec)),
        "low_attendance": [r for r, rec in sorted(students.items())
                           if calculate_attendance(rec) < MIN_ATTENDANCE],
    }


# --------------------------------------------------------------- REPORTS
def generate_report(roll, record):
    """Build a formatted report card string for one student."""
    avg = calculate_average(record)
    att_pct = calculate_attendance(record)
    best, weak = subject_extremes(record)
    line = "=" * 46
    rows = [line, "          STUDENT REPORT CARD", line,
            f"Roll No    : {roll}", f"Name       : {record['name']}",
            "-" * 46, f"{'Subject':<15}{'Marks':>8}{'Result':>12}", "-" * 46]
    for sub, m in record["marks"].items():
        rows.append(f"{sub:<15}{m:>8.1f}{('Pass' if m >= PASS_MARK else 'Fail'):>12}")
    rows += ["-" * 46,
             f"Total      : {calculate_total(record):.1f} / {100 * len(record['marks'])}",
             f"Average    : {avg:.2f}%",
             f"Grade      : {calculate_grade(avg)}",
             f"Best       : {best[0]} ({best[1]:.1f})",
             f"Weakest    : {weak[0]} ({weak[1]:.1f})",
             f"Attendance : {record['attendance']['attended']}/"
             f"{record['attendance']['total']} = {att_pct:.2f}%",
             f"Result     : {'PASS' if is_pass(record) else 'FAIL'}"]
    if att_pct < MIN_ATTENDANCE:
        rows.append(f"Remark     : Attendance below {MIN_ATTENDANCE:.0f}% - shortage")
    rows.append(line)
    return "\n".join(rows)


def generate_class_report(students):
    """Build a class summary string (ranking + statistics)."""
    stats = class_statistics(students)
    if stats is None:
        return "No student records available."
    out = ["=" * 56, "                CLASS SUMMARY REPORT", "=" * 56,
           f"{'Rank':<6}{'Roll':<8}{'Name':<24}{'Avg %':>8}{'Grade':>8}", "-" * 56]
    for rank, roll, name, avg in rank_students(students):
        out.append(f"{rank:<6}{roll:<8}{name:<24}{avg:>8.2f}{calculate_grade(avg):>8}")
    out += ["-" * 56, f"Students       : {stats['count']}",
            f"Class average  : {stats['class_average']}%",
            f"Topper         : {stats['topper'][1]} ({stats['topper'][2]}%)",
            f"Lowest         : {stats['lowest'][1]} ({stats['lowest'][2]}%)",
            f"Passed         : {stats['pass_count']} / {stats['count']}",
            f"Attendance <{MIN_ATTENDANCE:.0f}% : "
            f"{stats['low_attendance'] if stats['low_attendance'] else 'None'}",
            "=" * 56]
    return "\n".join(out)
