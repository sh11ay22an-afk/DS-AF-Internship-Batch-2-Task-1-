# Student Management System
A command-line application to manage student records using Python and SQLite, built with Object-Oriented Programming principles.

---

## Features

- **Add** new student records with input validation
- **View** all students in a formatted table
- **Search** students by Name, Email, Course, or ID
- **Update** individual fields of any student record
- **Delete** student records with a confirmation prompt
- **Statistics** dashboard (average GPA, highest/lowest, breakdown by course)
- **Persistent storage** using SQLite (auto-created `students.db` file)

---

## Project Structure

```
student_management_system/
├── main.py        # Application controller and CLI menu
├── student.py     # Student dataclass with validation and utility methods
├── database.py    # DatabaseManager class for all SQLite CRUD operations
├── students.db    # Auto-generated SQLite database (created on first run)
└── README.md      # Project documentation
```

---

## Requirements

- Python 3.10 or higher
- No external libraries required (uses Python standard library only)

---

## How to Run

```bash
# Clone or download the project folder
cd student_management_system

# Run the application
python main.py
```

---

## OOP Concepts Applied

| Concept | Where Used |
|---|---|
| **Classes & Objects** | `Student`, `DatabaseManager`, `StudentManagementSystem` |
| **Encapsulation** | Private DB connection (`_conn`, `_cursor`), internal methods prefixed with `_` |
| **Dataclass** | `Student` uses `@dataclass` for clean attribute definition |
| **Class Methods** | `Student.from_db_row()` — factory method to create instances from DB rows |
| **Context Manager** | `DatabaseManager` supports `with` statement via `__enter__`/`__exit__` |
| **Dunder Methods** | `Student.__str__()` and `__repr__()` for readable output |
| **Composition** | `StudentManagementSystem` composes `DatabaseManager` (HAS-A relationship) |
| **Single Responsibility** | Each class has one clear purpose |
| **Abstraction** | UI logic in `main.py`, DB logic in `database.py`, data model in `student.py` |

---

## Database Schema

```sql
CREATE TABLE students (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    name        TEXT    NOT NULL,
    age         INTEGER NOT NULL,
    email       TEXT    NOT NULL UNIQUE,
    course      TEXT    NOT NULL,
    gpa         REAL    NOT NULL,
    enrolled_at TEXT    NOT NULL
);
```

---

## Sample Usage

```
════════════════════════════════════════════════════
         STUDENT MANAGEMENT SYSTEM
════════════════════════════════════════════════════
  1.  Add New Student
  2.  View All Students
  3.  Search Student
  4.  Update Student
  5.  Delete Student
  6.  View Statistics
  0.  Exit
────────────────────────────────────────────────────
  Enter choice: 1

  Full Name   : Ali Hassan
  Age         : 20
  Email       : ali@example.com
  Course      : Computer Science
  GPA (0–4.0) : 3.8

  ✔  Student added! Assigned ID: 1

  ┌────────────────────────────────────────────────┐
  │  ID       : 1                                  │
  │  Name     : Ali Hassan                         │
  │  Age      : 20                                 │
  │  Email    : ali@example.com                    │
  │  Course   : Computer Science                   │
  │  GPA      : 3.80  (A+)                        │
  │  Enrolled : 2025-08-15 14:32:00               │
  └────────────────────────────────────────────────┘
```

---

## Author

Built as an internship task to demonstrate Python OOP, SQLite integration, and clean software design.
