import os
import sqlite3
from typing import List, Tuple, Optional, Any


class TodoDB:
    def __init__(self, db_path: Optional[str] = None) -> None:
        base_dir = os.path.dirname(os.path.abspath(__file__))
        self.db_path = db_path or os.path.join(base_dir, "data", "todo.db")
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
                CREATE TABLE IF NOT EXISTS tasks (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    title TEXT NOT NULL,
                    description TEXT,
                    status TEXT NOT NULL DEFAULT 'pending',
                    created_at TEXT DEFAULT (datetime('now'))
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
    def add_task(self, title: str, description: str, status: str = "pending") -> int:
        with self._connect() as con:
            c = con.cursor(); c.execute(
                "INSERT INTO tasks (title, description, status) VALUES (?, ?, ?)",
                (title, description, status),
            ); con.commit(); return c.lastrowid

    def update_task(self, tid: int, title: str, description: str, status: str) -> None:
        with self._connect() as con:
            c = con.cursor(); c.execute(
                "UPDATE tasks SET title=?, description=?, status=? WHERE id=?",
                (title, description, status, int(tid)),
            ); con.commit()

    def delete_task(self, tid: int) -> None:
        with self._connect() as con:
            c = con.cursor(); c.execute("DELETE FROM tasks WHERE id=?", (int(tid),)); con.commit()

    def list_tasks(self) -> List[Tuple[Any, ...]]:
        with self._connect() as con:
            c = con.cursor(); c.execute("SELECT id, title, description, status, created_at FROM tasks ORDER BY id DESC"); return c.fetchall()

    def search_tasks(self, keyword: str) -> List[Tuple[Any, ...]]:
        like = f"%{keyword.strip()}%"
        with self._connect() as con:
            c = con.cursor(); c.execute(
                """
                SELECT id, title, description, status, created_at
                FROM tasks
                WHERE title LIKE ? OR description LIKE ? OR status LIKE ?
                ORDER BY id DESC
                """,
                (like, like, like),
            ); return c.fetchall()

    # Dashboard
    def total_tasks(self) -> int:
        with self._connect() as con:
            c = con.cursor(); c.execute("SELECT COUNT(1) FROM tasks"); return int(c.fetchone()[0] or 0)

    def total_completed(self) -> int:
        with self._connect() as con:
            c = con.cursor(); c.execute("SELECT COUNT(1) FROM tasks WHERE status='done'"); return int(c.fetchone()[0] or 0)