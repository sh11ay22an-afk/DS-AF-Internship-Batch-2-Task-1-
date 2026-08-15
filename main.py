"""
main.py - Entry point for the Student Management System
Run: python main.py
"""

import os
from student import Student
from database import DatabaseManager


class StudentManagementSystem:
    """
    Main application controller (MVC-inspired).
    Handles user interaction and delegates to DatabaseManager.
    Applies: composition, encapsulation, single responsibility.
    """

    MENU_WIDTH = 52

    def __init__(self):
        self._db = DatabaseManager()

    # ── Display Helpers ──────────────────────────────────────────────────────
    @staticmethod
    def _clear():
        os.system("cls" if os.name == "nt" else "clear")

    def _header(self, title: str = "STUDENT MANAGEMENT SYSTEM"):
        print("\n" + "═" * self.MENU_WIDTH)
        print(f"  {title.center(self.MENU_WIDTH - 4)}")
        print("═" * self.MENU_WIDTH)

    def _divider(self):
        print("─" * self.MENU_WIDTH)

    def _ok(self, msg: str):
        print(f"\n  ✔  {msg}")

    def _err(self, msg: str):
        print(f"\n  ✘  {msg}")

    def _pause(self):
        input("\n  Press Enter to continue...")

    # ── Input Helpers ────────────────────────────────────────────────────────
    def _int_input(self, prompt: str, lo: int = None, hi: int = None) -> int:
        while True:
            try:
                val = int(input(prompt))
                if lo is not None and val < lo:
                    print(f"  [!] Must be ≥ {lo}")
                    continue
                if hi is not None and val > hi:
                    print(f"  [!] Must be ≤ {hi}")
                    continue
                return val
            except ValueError:
                print("  [!] Enter a valid whole number.")

    def _float_input(self, prompt: str, lo: float = 0.0, hi: float = 4.0) -> float:
        while True:
            try:
                val = float(input(prompt))
                if lo <= val <= hi:
                    return val
                print(f"  [!] Must be between {lo} and {hi}")
            except ValueError:
                print("  [!] Enter a valid decimal number.")

    # ── Menu ─────────────────────────────────────────────────────────────────
    def _show_menu(self):
        self._header()
        print("  1.  Add New Student")
        print("  2.  View All Students")
        print("  3.  Search Student")
        print("  4.  Update Student")
        print("  5.  Delete Student")
        print("  6.  View Statistics")
        print("  0.  Exit")
        self._divider()

    # ── Feature: Add ─────────────────────────────────────────────────────────
    def _add_student(self):
        self._header("ADD NEW STUDENT")
        self._divider()

        name   = input("  Full Name   : ").strip()
        age    = self._int_input("  Age         : ", 5, 100)
        email  = input("  Email       : ").strip()
        course = input("  Course      : ").strip()
        gpa    = self._float_input("  GPA (0–4.0) : ")

        student = Student(name=name, age=age, email=email, course=course, gpa=gpa)
        errors = student.validate()

        if errors:
            print("\n  Validation failed:")
            for e in errors:
                print(f"    • {e}")
            return

        success, msg = self._db.add_student(student)
        self._ok(msg) if success else self._err(msg)
        if success:
            print(student)

    # ── Feature: View All ────────────────────────────────────────────────────
    def _view_all(self):
        self._header("ALL STUDENTS")
        students = self._db.get_all_students()

        if not students:
            self._err("No student records found.")
            return

        print(f"  Total records: {len(students)}")
        for s in students:
            print(s)

    # ── Feature: Search ──────────────────────────────────────────────────────
    def _search_student(self):
        self._header("SEARCH STUDENT")
        self._divider()
        print("  Search by:  1. Name   2. Email   3. Course   4. ID")
        choice = self._int_input("  Choose (1–4): ", 1, 4)
        field = {1: "name", 2: "email", 3: "course", 4: "id"}[choice]

        query = input(f"  Enter {field.capitalize()}: ").strip()
        if not query:
            self._err("Query cannot be empty.")
            return

        results = self._db.search_students(query, field)
        if not results:
            self._err("No matching records found.")
        else:
            print(f"\n  Found {len(results)} result(s):")
            for s in results:
                print(s)

    # ── Feature: Update ──────────────────────────────────────────────────────
    def _update_student(self):
        self._header("UPDATE STUDENT")
        self._divider()

        sid = self._int_input("  Enter Student ID: ", 1)
        found = self._db.search_students(str(sid), "id")

        if not found:
            self._err("No student found with that ID.")
            return

        current = found[0]
        print(f"\n  Current record:{current}")
        print("\n  Enter new values (leave blank to keep current):")
        self._divider()

        updates = {}

        name = input(f"  Name   [{current.name}]: ").strip()
        if name:
            updates["name"] = name

        age_str = input(f"  Age    [{current.age}]: ").strip()
        if age_str:
            try:
                a = int(age_str)
                if 5 <= a <= 100:
                    updates["age"] = a
                else:
                    print("  [!] Age out of range — skipped.")
            except ValueError:
                print("  [!] Invalid age — skipped.")

        email = input(f"  Email  [{current.email}]: ").strip()
        if email:
            updates["email"] = email

        course = input(f"  Course [{current.course}]: ").strip()
        if course:
            updates["course"] = course

        gpa_str = input(f"  GPA    [{current.gpa}]: ").strip()
        if gpa_str:
            try:
                g = float(gpa_str)
                if 0.0 <= g <= 4.0:
                    updates["gpa"] = g
                else:
                    print("  [!] GPA out of range — skipped.")
            except ValueError:
                print("  [!] Invalid GPA — skipped.")

        if not updates:
            self._err("No changes entered.")
            return

        success, msg = self._db.update_student(sid, **updates)
        self._ok(msg) if success else self._err(msg)

    # ── Feature: Delete ──────────────────────────────────────────────────────
    def _delete_student(self):
        self._header("DELETE STUDENT")
        self._divider()

        sid = self._int_input("  Enter Student ID: ", 1)
        found = self._db.search_students(str(sid), "id")

        if not found:
            self._err("No student found with that ID.")
            return

        print(f"\n  Record to delete:{found[0]}")
        confirm = input("\n  Type 'yes' to confirm deletion: ").strip().lower()

        if confirm == "yes":
            success, msg = self._db.delete_student(sid)
            self._ok(msg) if success else self._err(msg)
        else:
            print("\n  Deletion cancelled.")

    # ── Feature: Statistics ──────────────────────────────────────────────────
    def _show_stats(self):
        self._header("STATISTICS")
        stats = self._db.get_statistics()

        if stats["total"] == 0:
            self._err("No data available.")
            return

        self._divider()
        print(f"  Total Students   : {stats['total']}")
        print(f"  Average GPA      : {stats['avg_gpa']:.2f}")
        print(f"  Highest GPA      : {stats['highest_gpa']:.2f}")
        print(f"  Lowest GPA       : {stats['lowest_gpa']:.2f}")

        if stats["by_course"]:
            self._divider()
            print("  Students by Course:")
            for row in stats["by_course"]:
                print(f"    • {row['course']:<25} {row['count']} student(s)  |  Avg GPA: {row['avg_gpa']}")

    # ── Main Loop ────────────────────────────────────────────────────────────
    def run(self):
        self._clear()
        print("\n  Welcome to the Student Management System!")
        print("  Powered by Python + SQLite\n")

        actions = {
            "1": self._add_student,
            "2": self._view_all,
            "3": self._search_student,
            "4": self._update_student,
            "5": self._delete_student,
            "6": self._show_stats,
        }

        while True:
            self._show_menu()
            choice = input("  Enter choice: ").strip()

            if choice == "0":
                print("\n  Goodbye! 👋\n")
                self._db.close()
                break
            elif choice in actions:
                actions[choice]()
                self._pause()
            else:
                self._err("Invalid choice. Please select 0–6.")
                self._pause()


# ── Entry Point ──────────────────────────────────────────────────────────────
if __name__ == "__main__":
    app = StudentManagementSystem()
    app.run()
