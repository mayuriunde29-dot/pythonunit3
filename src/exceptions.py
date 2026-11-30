"""Custom exceptions for the Student Record and Academic Management System."""


class StudentSystemError(Exception):
    """Base class for all application-specific errors."""


class InvalidMarksError(StudentSystemError):
    """Raised when marks are not a number between 0 and 100."""


class InvalidRollNumberError(StudentSystemError):
    """Raised when a roll number is empty or not a positive integer."""


class StudentNotFoundError(StudentSystemError):
    """Raised when no student exists for a given roll number / name."""


class DuplicateStudentError(StudentSystemError):
    """Raised when adding a roll number that already exists."""


class InvalidAttendanceError(StudentSystemError):
    """Raised when attendance values are inconsistent or negative."""


class InvalidChoiceError(StudentSystemError):
    """Raised when a menu choice is not one of the available options."""
