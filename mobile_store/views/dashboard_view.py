import tkinter as tk
from tkinter import ttk
from typing import Callable


class DashboardView(tk.Frame):
    """Simple dashboard showing total items and total sales amount."""

    def __init__(self, master: tk.Misc,
                 total_products: Callable[[], int],
                 total_sales_amount: Callable[[], float]):
        super().__init__(master)
        self._total_products = total_products
        self._total_sales_amount = total_sales_amount
        self._build()
        self.refresh()

    def _build(self) -> None:
        self.columnconfigure(0, weight=1)
        self.columnconfigure(1, weight=1)

        title = tk.Label(self, text="Dashboard", font=("Segoe UI", 12, "bold"))
        title.grid(row=0, column=0, columnspan=2, sticky="w", padx=8, pady=8)

        self.total_items_var = tk.StringVar(value="0")
        self.total_sales_var = tk.StringVar(value="0.00")

        card1 = ttk.LabelFrame(self, text="Total Items")
        card1.grid(row=1, column=0, sticky="nsew", padx=8, pady=8)
        tk.Label(card1, textvariable=self.total_items_var, font=("Segoe UI", 18, "bold"))\
            .pack(padx=16, pady=16)

        card2 = ttk.LabelFrame(self, text="Total Sales ($)")
        card2.grid(row=1, column=1, sticky="nsew", padx=8, pady=8)
        tk.Label(card2, textvariable=self.total_sales_var, font=("Segoe UI", 18, "bold"))\
            .pack(padx=16, pady=16)

        tk.Button(self, text="Refresh", command=self.refresh).grid(row=2, column=1, sticky="e", padx=8, pady=(0, 8))

    def refresh(self) -> None:
        try:
            items = self._total_products()
            sales = self._total_sales_amount()
            self.total_items_var.set(str(items))
            self.total_sales_var.set(f"{sales:.2f}")
        except Exception as ex:
            # Keep it simple; avoid messagebox spam on dashboard
            self.total_items_var.set("-")
            self.total_sales_var.set("-")