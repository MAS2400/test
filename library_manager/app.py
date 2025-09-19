import tkinter as tk
from tkinter import messagebox
from typing import Optional

from db import LibraryDB
from views.login_view import LoginView
from views.main_view import MainView


class LibraryApp:
    def __init__(self) -> None:
        self.db = LibraryDB()
        self.root: Optional[tk.Tk] = None
        self._build_root(); self._show_login()

    def _build_root(self) -> None:
        self.root = tk.Tk(); self.root.title("Library Manager"); self.root.geometry("820x520")

    def _clear_root(self) -> None:
        for w in self.root.winfo_children(): w.destroy()

    def _show_login(self) -> None:
        self._clear_root()
        LoginView(self.root, on_login=self.db.validate_user, on_success=self._show_main).pack(fill=tk.BOTH, expand=True)

    def _show_main(self) -> None:
        self._clear_root()
        books_deps = {
            "fetch_all": self.db.list_books,
            "search": self.db.search_books,
            "add": self.db.add_book,
            "update": self.db.update_book,
            "delete": self.db.delete_book,
        }
        dashboard_deps = {
            "total_books": self.db.total_books,
            "total_borrowed": self.db.total_borrowed,
        }
        MainView(self.root, books_deps, dashboard_deps, on_logout=self._on_logout).pack(fill=tk.BOTH, expand=True)

    def _on_logout(self) -> None:
        if messagebox.askyesno("Logout", "Do you want to logout?"): self._show_login()

    def run(self) -> None:
        if self.root is None: self._build_root()
        self.root.mainloop()


if __name__ == "__main__":
    LibraryApp().run()