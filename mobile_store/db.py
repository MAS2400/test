import os
import sqlite3
from typing import List, Tuple, Optional, Any


class Database:
    """Simple SQLite wrapper for the Mobile Store app.

    Not production-grade. Plain passwords, minimal error handling.
    """

    def __init__(self, db_path: Optional[str] = None) -> None:
        base_dir = os.path.dirname(os.path.abspath(__file__))
        self.db_path = db_path or os.path.join(base_dir, "data", "mobile_store.db")
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
        self._ensure_initialized()

    # --- internal helpers ---
    def _connect(self) -> sqlite3.Connection:
        return sqlite3.connect(self.db_path)

    def _ensure_initialized(self) -> None:
        with self._connect() as con:
            cur = con.cursor()
            # Users table (very simple)
            cur.execute(
                """
                CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    username TEXT UNIQUE NOT NULL,
                    password TEXT NOT NULL
                )
                """
            )
            # Products table
            cur.execute(
                """
                CREATE TABLE IF NOT EXISTS products (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    brand TEXT,
                    price REAL NOT NULL,
                    stock INTEGER NOT NULL DEFAULT 0
                )
                """
            )
            # Sales table
            cur.execute(
                """
                CREATE TABLE IF NOT EXISTS sales (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    product_id INTEGER NOT NULL,
                    quantity INTEGER NOT NULL,
                    total REAL NOT NULL,
                    created_at TEXT DEFAULT (datetime('now')),
                    FOREIGN KEY(product_id) REFERENCES products(id)
                )
                """
            )
            # Seed a default user if none exists
            cur.execute("SELECT COUNT(1) FROM users")
            if cur.fetchone()[0] == 0:
                cur.execute(
                    "INSERT INTO users (username, password) VALUES (?, ?)",
                    ("admin", "admin"),  # NOTE: Plaintext for demo purposes only
                )
            con.commit()

    # --- users ---
    def validate_user(self, username: str, password: str) -> bool:
        with self._connect() as con:
            cur = con.cursor()
            cur.execute(
                "SELECT 1 FROM users WHERE username=? AND password=?",
                (username, password),
            )
            return cur.fetchone() is not None

    # --- products ---
    def add_product(self, name: str, brand: str, price: float, stock: int) -> int:
        with self._connect() as con:
            cur = con.cursor()
            cur.execute(
                "INSERT INTO products (name, brand, price, stock) VALUES (?, ?, ?, ?)",
                (name, brand, float(price), int(stock)),
            )
            con.commit()
            return cur.lastrowid

    def update_product(self, product_id: int, name: str, brand: str, price: float, stock: int) -> None:
        with self._connect() as con:
            cur = con.cursor()
            cur.execute(
                """
                UPDATE products
                SET name=?, brand=?, price=?, stock=?
                WHERE id=?
                """,
                (name, brand, float(price), int(stock), int(product_id)),
            )
            con.commit()

    def delete_product(self, product_id: int) -> None:
        with self._connect() as con:
            cur = con.cursor()
            cur.execute("DELETE FROM products WHERE id=?", (int(product_id),))
            con.commit()

    def list_products(self) -> List[Tuple[Any, ...]]:
        with self._connect() as con:
            cur = con.cursor()
            cur.execute("SELECT id, name, brand, price, stock FROM products ORDER BY id DESC")
            return cur.fetchall()

    def search_products(self, keyword: str) -> List[Tuple[Any, ...]]:
        like = f"%{keyword.strip()}%"
        with self._connect() as con:
            cur = con.cursor()
            cur.execute(
                """
                SELECT id, name, brand, price, stock
                FROM products
                WHERE name LIKE ? OR brand LIKE ?
                ORDER BY id DESC
                """,
                (like, like),
            )
            return cur.fetchall()

    # --- sales ---
    def record_sale(self, product_id: int, quantity: int) -> None:
        quantity = int(quantity)
        with self._connect() as con:
            cur = con.cursor()
            # Fetch current price and stock
            cur.execute("SELECT price, stock FROM products WHERE id=?", (int(product_id),))
            row = cur.fetchone()
            if not row:
                raise ValueError("Product not found")
            price, stock = float(row[0]), int(row[1])
            if quantity <= 0:
                raise ValueError("Quantity must be positive")
            if quantity > stock:
                raise ValueError("Not enough stock")
            total = round(price * quantity, 2)
            # Update stock and insert sale
            cur.execute("UPDATE products SET stock=stock-? WHERE id=?", (quantity, int(product_id)))
            cur.execute(
                "INSERT INTO sales (product_id, quantity, total) VALUES (?, ?, ?)",
                (int(product_id), quantity, total),
            )
            con.commit()

    def list_sales(self) -> List[Tuple[Any, ...]]:
        with self._connect() as con:
            cur = con.cursor()
            cur.execute(
                """
                SELECT s.id, p.name, s.quantity, s.total, s.created_at
                FROM sales s
                JOIN products p ON p.id = s.product_id
                ORDER BY s.id DESC
                """
            )
            return cur.fetchall()

    # --- aggregates for dashboard ---
    def total_products(self) -> int:
        """Total number of product entries."""
        with self._connect() as con:
            cur = con.cursor()
            cur.execute("SELECT COUNT(1) FROM products")
            val = cur.fetchone()[0]
            return int(val or 0)

    def total_sales_amount(self) -> float:
        """Total revenue (sum of sales totals)."""
        with self._connect() as con:
            cur = con.cursor()
            cur.execute("SELECT COALESCE(SUM(total), 0) FROM sales")
            val = cur.fetchone()[0]
            return float(val or 0.0)