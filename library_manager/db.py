import os
import sqlite3
from typing import List, Tuple, Optional, Any


class LibraryDB:
    """SQLite wrapper for a basic Library Manager app."""

    def __init__(self, db_path: Optional[str] = None) -> None:
        base_dir = os.path.dirname(os.path.abspath(__file__))
        self.db_path = db_path or os.path.join(base_dir, "data", "library.db")
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
        self._ensure_initialized()

    def _connect(self) -> sqlite3.Connection:
        return sqlite3.connect(self.db_path)

    def _ensure_initialized(self) -> None:
        with self._connect() as con:
            cur = con.cursor()
            cur.execute(
                """
                CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    username TEXT UNIQUE NOT NULL,
                    password TEXT NOT NULL
                )
                """
            )
            cur.execute(
                """
                CREATE TABLE IF NOT EXISTS books (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    title TEXT NOT NULL,
                    author TEXT NOT NULL,
                    year INTEGER,
                    copies INTEGER NOT NULL DEFAULT 0
                )
                """
            )
            cur.execute(
                """
                CREATE TABLE IF NOT EXISTS borrows (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    book_id INTEGER NOT NULL,
                    quantity INTEGER NOT NULL,
                    created_at TEXT DEFAULT (datetime('now')),
                    FOREIGN KEY(book_id) REFERENCES books(id)
                )
                """
            )
            cur.execute("SELECT COUNT(1) FROM users")
            if cur.fetchone()[0] == 0:
                cur.execute("INSERT INTO users (username, password) VALUES (?, ?)", ("admin", "admin"))
            con.commit()

    # Auth
    def validate_user(self, username: str, password: str) -> bool:
        with self._connect() as con:
            cur = con.cursor()
            cur.execute("SELECT 1 FROM users WHERE username=? AND password=?", (username, password))
            return cur.fetchone() is not None

    # CRUD Books
    def add_book(self, title: str, author: str, year: int, copies: int) -> int:
        with self._connect() as con:
            cur = con.cursor()
            cur.execute(
                "INSERT INTO books (title, author, year, copies) VALUES (?, ?, ?, ?)",
                (title, author, int(year), int(copies)),
            )
            con.commit()
            return cur.lastrowid

    def update_book(self, book_id: int, title: str, author: str, year: int, copies: int) -> None:
        with self._connect() as con:
            cur = con.cursor()
            cur.execute(
                "UPDATE books SET title=?, author=?, year=?, copies=? WHERE id=?",
                (title, author, int(year), int(copies), int(book_id)),
            )
            con.commit()

    def delete_book(self, book_id: int) -> None:
        with self._connect() as con:
            cur = con.cursor()
            cur.execute("DELETE FROM books WHERE id=?", (int(book_id),))
            con.commit()

    def list_books(self) -> List[Tuple[Any, ...]]:
        with self._connect() as con:
            cur = con.cursor()
            cur.execute("SELECT id, title, author, year, copies FROM books ORDER BY id DESC")
            return cur.fetchall()

    def search_books(self, keyword: str) -> List[Tuple[Any, ...]]:
        like = f"%{keyword.strip()}%"
        with self._connect() as con:
            cur = con.cursor()
            cur.execute(
                """
                SELECT id, title, author, year, copies
                FROM books
                WHERE title LIKE ? OR author LIKE ?
                ORDER BY id DESC
                """,
                (like, like),
            )
            return cur.fetchall()

    # Borrowing
    def borrow_book(self, book_id: int, qty: int) -> None:
        qty = int(qty)
        with self._connect() as con:
            cur = con.cursor()
            cur.execute("SELECT copies FROM books WHERE id=?", (int(book_id),))
            row = cur.fetchone()
            if not row:
                raise ValueError("Book not found")
            copies = int(row[0])
            if qty <= 0:
                raise ValueError("Quantity must be positive")
            if qty > copies:
                raise ValueError("Not enough copies")
            cur.execute("UPDATE books SET copies=copies-? WHERE id=?", (qty, int(book_id)))
            cur.execute("INSERT INTO borrows (book_id, quantity) VALUES (?, ?)", (int(book_id), qty))
            con.commit()

    def list_borrows(self) -> List[Tuple[Any, ...]]:
        with self._connect() as con:
            cur = con.cursor()
            cur.execute(
                """
                SELECT b.id, bk.title, b.quantity, b.created_at
                FROM borrows b
                JOIN books bk ON bk.id = b.book_id
                ORDER BY b.id DESC
                """
            )
            return cur.fetchall()

    # Dashboard
    def total_books(self) -> int:
        with self._connect() as con:
            cur = con.cursor()
            cur.execute("SELECT COUNT(1) FROM books")
            return int(cur.fetchone()[0] or 0)

    def total_borrowed(self) -> int:
        with self._connect() as con:
            cur = con.cursor()
            cur.execute("SELECT COALESCE(SUM(quantity), 0) FROM borrows")
            return int(cur.fetchone()[0] or 0)