"""Input validation helpers. Each raises a custom exception on bad input."""

from exceptions import (InvalidMarksError, InvalidRollNumberError,
                        InvalidAttendanceError)

SUBJECTS = ["Maths", "Science", "English", "Computer", "History"]
MIN_MARKS, MAX_MARKS = 0, 100


def validate_roll(value):
    """Return roll number as a positive int, or raise InvalidRollNumberError."""
    try:
        roll = int(str(value).strip())
    except (ValueError, TypeError):
        raise InvalidRollNumberError(
            f"Roll number '{value}' is not a whole number.")
    if roll <= 0:
        raise InvalidRollNumberError("Roll number must be greater than 0.")
    return roll


def validate_marks(value):
    """Return marks as float within 0-100, or raise InvalidMarksError."""
    try:
        marks = float(str(value).strip())
    except (ValueError, TypeError):
        raise InvalidMarksError(f"Marks '{value}' is not a number.")
    if not (MIN_MARKS <= marks <= MAX_MARKS):
        raise InvalidMarksError(
            f"Marks must be between {MIN_MARKS} and {MAX_MARKS}, got {marks}.")
    return marks


def validate_name(value):
    """Return a cleaned name; must be non-empty and contain a letter."""
    name = str(value).strip()
    if not name or not any(ch.isalpha() for ch in name):
        raise ValueError("Name cannot be empty and must contain letters.")
    return name.title()


def validate_attendance(total, attended):
    """Return (total, attended) as ints; attended must not exceed total."""
    try:
        total, attended = int(total), int(attended)
    except (ValueError, TypeError):
        raise InvalidAttendanceError("Attendance values must be whole numbers.")
    if total <= 0 or attended < 0:
        raise InvalidAttendanceError(
            "Total classes must be > 0 and attended classes cannot be negative.")
    if attended > total:
        raise InvalidAttendanceError(
            "Attended classes cannot exceed total classes.")
    return total, attended
