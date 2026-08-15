"""
student.py - Student entity class using OOP and dataclasses
"""

from dataclasses import dataclass, field
from datetime import datetime


@dataclass
class Student:
    """
    Represents a student record with full OOP encapsulation.
    Applies: dataclasses, validation, encapsulation, dunder methods.
    """
    name: str
    age: int
    email: str
    course: str
    gpa: float
    student_id: int = None
    enrolled_at: str = field(
        default_factory=lambda: datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    )

    # ── Validation ──────────────────────────────────────────────────────────
    def validate(self) -> list[str]:
        """Returns a list of validation error messages (empty = valid)."""
        errors = []
        if not self.name or len(self.name.strip()) < 2:
            errors.append("Name must be at least 2 characters.")
        if not (5 <= self.age <= 100):
            errors.append("Age must be between 5 and 100.")
        if not self.email or "@" not in self.email or "." not in self.email:
            errors.append("Invalid email address.")
        if not self.course or len(self.course.strip()) < 2:
            errors.append("Course must be at least 2 characters.")
        if not (0.0 <= self.gpa <= 4.0):
            errors.append("GPA must be between 0.0 and 4.0.")
        return errors

    # ── Helpers ─────────────────────────────────────────────────────────────
    def get_letter_grade(self) -> str:
        """Converts numeric GPA to letter grade."""
        thresholds = [
            (3.7, "A+"), (3.3, "A"), (3.0, "A-"),
            (2.7, "B+"), (2.3, "B"), (2.0, "B-"),
            (1.7, "C+"), (1.3, "C"), (1.0, "C-"),
            (0.0, "F"),
        ]
        for cutoff, grade in thresholds:
            if self.gpa >= cutoff:
                return grade
        return "F"

    def to_db_tuple(self) -> tuple:
        """Converts Student to a tuple for DB insertion."""
        return (self.name, self.age, self.email, self.course, self.gpa, self.enrolled_at)

    @classmethod
    def from_db_row(cls, row: tuple) -> "Student":
        """Factory method: creates Student from a SQLite row."""
        s = cls(
            name=row[1], age=row[2], email=row[3],
            course=row[4], gpa=row[5]
        )
        s.student_id = row[0]
        s.enrolled_at = row[6]
        return s

    # ── Dunder Methods ───────────────────────────────────────────────────────
    def __str__(self) -> str:
        line = "─" * 48
        return (
            f"\n  ┌{line}┐\n"
            f"  │  ID       : {str(self.student_id):<38}│\n"
            f"  │  Name     : {self.name:<38}│\n"
            f"  │  Age      : {str(self.age):<38}│\n"
            f"  │  Email    : {self.email:<38}│\n"
            f"  │  Course   : {self.course:<38}│\n"
            f"  │  GPA      : {f'{self.gpa:.2f}  ({self.get_letter_grade()})':<38}│\n"
            f"  │  Enrolled : {self.enrolled_at:<38}│\n"
            f"  └{line}┘"
        )

    def __repr__(self) -> str:
        return f"Student(id={self.student_id}, name='{self.name}', course='{self.course}')"
