import tkinter as tk
from tkinter import messagebox
from typing import Optional

from db import Database
from views.login_view import LoginView
from views.main_view import MainView


class MobileStoreApp:
    """Tkinter app entry point.

    Structure:
    - Login screen
    - Main screen with tabs (Inventory, Sales)

    Notes:
    - Minimal validation, plaintext password for demo.
    - "admin" / "admin" are default credentials.
    """

    def __init__(self) -> None:
        self.db = Database()
        self.root: Optional[tk.Tk] = None
        self._build_root()
        self._show_login()

    # --- root window ---
    def _build_root(self) -> None:
        self.root = tk.Tk()
        self.root.title("Mobile Store")
        self.root.geometry("820x520")
        try:
            self.root.iconbitmap(False, "")  # harmless no-op, keeps code simple
        except Exception:
            pass

    # --- views ---
    def _clear_root(self) -> None:
        for w in self.root.winfo_children():
            w.destroy()

    def _show_login(self) -> None:
        self._clear_root()
        view = LoginView(self.root, on_login=self.db.validate_user, on_success=self._show_main)
        view.pack(fill=tk.BOTH, expand=True)

    def _show_main(self) -> None:
        self._clear_root()
        inv_deps = {
            "fetch_all": self.db.list_products,
            "search": self.db.search_products,
            "add": self.db.add_product,
            "update": self.db.update_product,
            "delete": self.db.delete_product,
        }
        sales_deps = {
            "products_provider": self.db.list_products,
            "record_sale": self.db.record_sale,
            "list_sales": self.db.list_sales,
        }
        dashboard_deps = {
            "total_products": self.db.total_products,
            "total_sales_amount": self.db.total_sales_amount,
        }
        view = MainView(self.root, inv_deps, sales_deps, dashboard_deps, on_logout=self._on_logout)
        view.pack(fill=tk.BOTH, expand=True)

    def _on_logout(self) -> None:
        if messagebox.askyesno("Logout", "Do you want to logout?"):
            self._show_login()

    # --- run ---
    def run(self) -> None:
        if self.root is None:
            self._build_root()
        self.root.mainloop()


if __name__ == "__main__":
    MobileStoreApp().run()