import tkinter as tk
from tkinter import messagebox
from typing import Optional

from db import TodoDB
from views.login_view import LoginView
from views.main_view import MainView


class TodoApp:
    def __init__(self) -> None:
        self.db = TodoDB()
        self.root: Optional[tk.Tk] = None
        self._build_root(); self._show_login()
    def _build_root(self) -> None:
        self.root = tk.Tk(); self.root.title("To-Do Manager"); self.root.geometry("820x520")
    def _clear_root(self) -> None:
        for w in self.root.winfo_children(): w.destroy()
    def _show_login(self) -> None:
        self._clear_root(); LoginView(self.root, on_login=self.db.validate_user, on_success=self._show_main).pack(fill=tk.BOTH, expand=True)
    def _show_main(self) -> None:
        self._clear_root()
        tasks_deps = {
            "fetch_all": self.db.list_tasks,
            "search": self.db.search_tasks,
            "add": self.db.add_task,
            "update": self.db.update_task,
            "delete": self.db.delete_task,
        }
        dashboard_deps = {
            "total_tasks": self.db.total_tasks,
            "total_completed": self.db.total_completed,
        }
        MainView(self.root, tasks_deps, dashboard_deps, on_logout=self._on_logout).pack(fill=tk.BOTH, expand=True)
    def _on_logout(self) -> None:
        if messagebox.askyesno("Logout", "Do you want to logout?"): self._show_login()
    def run(self) -> None:
        if self.root is None: self._build_root()
        self.root.mainloop()


if __name__ == "__main__":
    TodoApp().run()