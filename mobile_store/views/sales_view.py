import tkinter as tk
from tkinter import ttk, messagebox
from typing import Callable, List, Tuple, Any


class SalesView(tk.Frame):
    """Sales view: record a sale, list sales."""

    def __init__(self, master: tk.Misc,
                 products_provider: Callable[[], List[Tuple[Any, ...]]],
                 record_sale: Callable[[int, int], None],
                 list_sales: Callable[[], List[Tuple[Any, ...]]]):
        super().__init__(master)
        self.products_provider = products_provider
        self.record_sale = record_sale
        self.list_sales = list_sales
        self._build()
        self.refresh()

    def _build(self) -> None:
        self.rowconfigure(1, weight=1)
        self.columnconfigure(0, weight=1)

        header = tk.Label(self, text="Sales", font=("Segoe UI", 12, "bold"))
        header.grid(row=0, column=0, sticky="w", padx=8, pady=6)

        form = tk.LabelFrame(self, text="Record Sale")
        form.grid(row=0, column=1, sticky="e", padx=8, pady=6)

        tk.Label(form, text="Product").grid(row=0, column=0, padx=6, pady=4)
        tk.Label(form, text="Qty").grid(row=0, column=1, padx=6, pady=4)

        self.product_var = tk.StringVar()
        self.qty_var = tk.StringVar(value="1")

        self.product_combo = ttk.Combobox(form, textvariable=self.product_var, width=28, state="readonly")
        self.product_combo.grid(row=1, column=0, padx=6, pady=4)

        tk.Entry(form, textvariable=self.qty_var, width=6).grid(row=1, column=1, padx=6, pady=4)

        tk.Button(form, text="Sell", command=self._on_sell).grid(row=1, column=2, padx=6, pady=4)
        tk.Button(form, text="Refresh", command=self.refresh).grid(row=1, column=3, padx=6, pady=4)

        cols = ("id", "product", "qty", "total", "created_at")
        self.tree = ttk.Treeview(self, columns=cols, show="headings", height=10)
        for c in cols:
            self.tree.heading(c, text=c.capitalize())
        self.tree.column("id", width=60, anchor="center")
        self.tree.column("product", width=200)
        self.tree.column("qty", width=60, anchor="center")
        self.tree.column("total", width=80, anchor="e")
        self.tree.column("created_at", width=160)
        self.tree.grid(row=1, column=0, columnspan=2, sticky="nsew", padx=8)

    def _on_sell(self) -> None:
        try:
            label = self.product_var.get()
            if not label:
                raise ValueError("Select a product")
            # label format: "<id> - <name> (stock: N)"
            pid = int(label.split(" - ")[0])
            qty = int(self.qty_var.get())
            self.record_sale(pid, qty)
            messagebox.showinfo("Sold", "Sale recorded")
            self.refresh()
        except Exception as ex:
            messagebox.showerror("Sale Failed", str(ex))

    def _load_sales(self, rows: List[Tuple[Any, ...]]) -> None:
        for r in self.tree.get_children():
            self.tree.delete(r)
        for row in rows:
            self.tree.insert("", tk.END, values=row)

    def refresh(self) -> None:
        # reload product dropdown
        prods = self.products_provider()
        labels = [f"{r[0]} - {r[1]} (stock: {r[4]})" for r in prods]
        self.product_combo["values"] = labels
        if labels:
            self.product_combo.current(0)
        # reload sales table
        self._load_sales(self.list_sales())