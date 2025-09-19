import os
import sqlite3
from typing import List, Tuple, Optional, Any


class StudentDB:
    def __init__(self, db_path: Optional[str] = None) -> None:
        base_dir = os.path.dirname(os.path.abspath(__file__))
        self.db_path = db_path or os.path.join(base_dir, "data", "students.db")
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
        self._ensure_initialized()

    def _connect(self) -> sqlite3.Connection:
        return sqlite3.connect(self.db_path)

    def _ensure_initialized(self) -> None:
        with self._connect() as con:
            c = con.cursor()
            c.execute("""
                CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    username TEXT UNIQUE NOT NULL,
                    password TEXT NOT NULL
                )
            """)
            c.execute("""
                CREATE TABLE IF NOT EXISTS students (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    roll_no TEXT UNIQUE,
                    grade TEXT,
                    age INTEGER
                )
            """)
            c.execute("SELECT COUNT(1) FROM users")
            if c.fetchone()[0] == 0:
                c.execute("INSERT INTO users (username, password) VALUES (?, ?)", ("admin", "admin"))
            con.commit()

    # Auth
    def validate_user(self, u: str, p: str) -> bool:
        with self._connect() as con:
            c = con.cursor(); c.execute("SELECT 1 FROM users WHERE username=? AND password=?", (u, p))
            return c.fetchone() is not None

    # CRUD
    def add_student(self, name: str, roll_no: str, grade: str, age: int) -> int:
        with self._connect() as con:
            c = con.cursor(); c.execute(
                "INSERT INTO students (name, roll_no, grade, age) VALUES (?, ?, ?, ?)",
                (name, roll_no, grade, int(age)),
            ); con.commit(); return c.lastrowid

    def update_student(self, sid: int, name: str, roll_no: str, grade: str, age: int) -> None:
        with self._connect() as con:
            c = con.cursor(); c.execute(
                "UPDATE students SET name=?, roll_no=?, grade=?, age=? WHERE id=?",
                (name, roll_no, grade, int(age), int(sid)),
            ); con.commit()

    def delete_student(self, sid: int) -> None:
        with self._connect() as con:
            c = con.cursor(); c.execute("DELETE FROM students WHERE id=?", (int(sid),)); con.commit()

    def list_students(self) -> List[Tuple[Any, ...]]:
        with self._connect() as con:
            c = con.cursor(); c.execute("SELECT id, name, roll_no, grade, age FROM students ORDER BY id DESC"); return c.fetchall()

    def search_students(self, keyword: str) -> List[Tuple[Any, ...]]:
        like = f"%{keyword.strip()}%"
        with self._connect() as con:
            c = con.cursor(); c.execute(
                """
                SELECT id, name, roll_no, grade, age
                FROM students
                WHERE name LIKE ? OR roll_no LIKE ? OR grade LIKE ?
                ORDER BY id DESC
                """,
                (like, like, like),
            ); return c.fetchall()

    # Dashboard
    def total_students(self) -> int:
        with self._connect() as con:
            c = con.cursor(); c.execute("SELECT COUNT(1) FROM students"); return int(c.fetchone()[0] or 0)

    def total_grades(self) -> int:
        with self._connect() as con:
            c = con.cursor(); c.execute("SELECT COUNT(DISTINCT grade) FROM students"); return int(c.fetchone()[0] or 0)