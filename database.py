"""
database.py - DatabaseManager class for all SQLite CRUD operations
"""

import sqlite3
from student import Student


class DatabaseManager:
    """
    Handles all database interactions using the Repository Pattern.
    Applies: encapsulation, context manager support (__enter__/__exit__),
             abstraction, and single responsibility principle.
    """

    DB_FILE = "students.db"

    def __init__(self, db_name: str = None):
        self._db_name = db_name or self.DB_FILE
        self._conn: sqlite3.Connection = None
        self._cursor: sqlite3.Cursor = None
        self._connect()
        self._create_table()

    # ── Context Manager Support ──────────────────────────────────────────────
    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()

    # ── Internal Methods ─────────────────────────────────────────────────────
    def _connect(self):
        self._conn = sqlite3.connect(self._db_name)
        self._cursor = self._conn.cursor()

    def _create_table(self):
        self._cursor.execute("""
            CREATE TABLE IF NOT EXISTS students (
                id          INTEGER PRIMARY KEY AUTOINCREMENT,
                name        TEXT    NOT NULL,
                age         INTEGER NOT NULL,
                email       TEXT    NOT NULL UNIQUE,
                course      TEXT    NOT NULL,
                gpa         REAL    NOT NULL,
                enrolled_at TEXT    NOT NULL
            )
        """)
        self._conn.commit()

    # ── CRUD Operations ──────────────────────────────────────────────────────
    def add_student(self, student: Student) -> tuple[bool, str]:
        """INSERT a new student record."""
        try:
            self._cursor.execute("""
                INSERT INTO students (name, age, email, course, gpa, enrolled_at)
                VALUES (?, ?, ?, ?, ?, ?)
            """, student.to_db_tuple())
            self._conn.commit()
            student.student_id = self._cursor.lastrowid
            return True, f"Student added! Assigned ID: {student.student_id}"
        except sqlite3.IntegrityError:
            return False, "A student with this email already exists."
        except Exception as e:
            return False, f"Unexpected error: {e}"

    def update_student(self, student_id: int, **fields) -> tuple[bool, str]:
        """UPDATE specific fields of a student by ID."""
        allowed = {"name", "age", "email", "course", "gpa"}
        updates = {k: v for k, v in fields.items() if k in allowed and v is not None}

        if not updates:
            return False, "No valid fields provided for update."

        set_clause = ", ".join(f"{col} = ?" for col in updates)
        values = list(updates.values()) + [student_id]

        try:
            self._cursor.execute(
                f"UPDATE students SET {set_clause} WHERE id = ?", values
            )
            if self._cursor.rowcount == 0:
                return False, "No student found with that ID."
            self._conn.commit()
            return True, "Student record updated successfully."
        except sqlite3.IntegrityError:
            return False, "Email already belongs to another student."
        except Exception as e:
            return False, f"Unexpected error: {e}"

    def delete_student(self, student_id: int) -> tuple[bool, str]:
        """DELETE a student record by ID."""
        try:
            self._cursor.execute("DELETE FROM students WHERE id = ?", (student_id,))
            if self._cursor.rowcount == 0:
                return False, "No student found with that ID."
            self._conn.commit()
            return True, "Student deleted successfully."
        except Exception as e:
            return False, f"Unexpected error: {e}"

    def search_students(self, query: str, field: str = "name") -> list[Student]:
        """SELECT students matching a query in a given field."""
        allowed = {"name", "email", "course", "id"}
        if field not in allowed:
            return []
        if field == "id":
            self._cursor.execute("SELECT * FROM students WHERE id = ?", (query,))
        else:
            self._cursor.execute(
                f"SELECT * FROM students WHERE {field} LIKE ?", (f"%{query}%",)
            )
        return [Student.from_db_row(row) for row in self._cursor.fetchall()]

    def get_all_students(self) -> list[Student]:
        """SELECT all students ordered by ID."""
        self._cursor.execute("SELECT * FROM students ORDER BY id ASC")
        return [Student.from_db_row(row) for row in self._cursor.fetchall()]

    def get_statistics(self) -> dict:
        """Returns aggregate stats from the students table."""
        self._cursor.execute(
            "SELECT COUNT(*), AVG(gpa), MAX(gpa), MIN(gpa) FROM students"
        )
        row = self._cursor.fetchone()

        # Course-wise breakdown
        self._cursor.execute(
            "SELECT course, COUNT(*), ROUND(AVG(gpa), 2) FROM students GROUP BY course"
        )
        courses = [
            {"course": r[0], "count": r[1], "avg_gpa": r[2]}
            for r in self._cursor.fetchall()
        ]

        return {
            "total":      row[0] or 0,
            "avg_gpa":    round(row[1] or 0, 2),
            "highest_gpa": row[2] or 0,
            "lowest_gpa": row[3] or 0,
            "by_course":  courses,
        }

    def close(self):
        """Close the database connection."""
        if self._conn:
            self._conn.close()
