import tkinter as tk
from tkinter import ttk
from typing import Callable
from .dashboard_view import DashboardView
from .inventory_view import InventoryView
from .sales_view import SalesView


class MainView(tk.Frame):
    """Main application window with tabs for Dashboard, Inventory and Sales."""

    def __init__(self, master: tk.Tk,
                 inventory_deps: dict,
                 sales_deps: dict,
                 dashboard_deps: dict,
                 on_logout: Callable[[], None]):
        super().__init__(master)
        self.on_logout = on_logout
        self._build(inventory_deps, sales_deps, dashboard_deps)

    def _build(self, inventory_deps: dict, sales_deps: dict, dashboard_deps: dict) -> None:
        # Header
        header = tk.Frame(self)
        header.pack(fill=tk.X)
        tk.Label(header, text="Mobile Store", font=("Segoe UI", 14, "bold")).pack(side=tk.LEFT, padx=8, pady=6)
        tk.Button(header, text="Logout", command=self.on_logout).pack(side=tk.RIGHT, padx=8)

        # Tabs
        notebook = ttk.Notebook(self)
        notebook.pack(fill=tk.BOTH, expand=True)

        # Dashboard first
        dash_tab = DashboardView(notebook,
                                 total_products=dashboard_deps["total_products"],
                                 total_sales_amount=dashboard_deps["total_sales_amount"]) 
        notebook.add(dash_tab, text="Dashboard")

        # Inventory
        inv_tab = InventoryView(notebook,
                                fetch_all=inventory_deps["fetch_all"],
                                search=inventory_deps["search"],
                                add=inventory_deps["add"],
                                update=inventory_deps["update"],
                                delete=inventory_deps["delete"]) 
        notebook.add(inv_tab, text="Inventory")

        # Sales
        sales_tab = SalesView(notebook,
                              products_provider=sales_deps["products_provider"],
                              record_sale=sales_deps["record_sale"],
                              list_sales=sales_deps["list_sales"]) 
        notebook.add(sales_tab, text="Sales")