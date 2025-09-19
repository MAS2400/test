import tkinter as tk
from tkinter import ttk, messagebox
from typing import Callable, List, Tuple, Any


class InventoryView(tk.Frame):
    """Inventory management: add, update, delete, search, list."""

    def __init__(self, master: tk.Misc,
                 fetch_all: Callable[[], List[Tuple[Any, ...]]],
                 search: Callable[[str], List[Tuple[Any, ...]]],
                 add: Callable[[str, str, float, int], int],
                 update: Callable[[int, str, str, float, int], None],
                 delete: Callable[[int], None]):
        super().__init__(master)
        self.fetch_all = fetch_all
        self.search = search
        self.add = add
        self.update = update
        self.delete = delete
        self.selected_id = None
        self._build()
        self.refresh()

    # --- UI ---
    def _build(self) -> None:
        self.rowconfigure(1, weight=1)
        self.columnconfigure(0, weight=1)

        header = tk.Label(self, text="Inventory", font=("Segoe UI", 12, "bold"))
        header.grid(row=0, column=0, sticky="w", padx=8, pady=6)

        # Search bar
        search_frame = tk.Frame(self)
        search_frame.grid(row=0, column=1, sticky="e", padx=8)
        tk.Label(search_frame, text="Search:").pack(side=tk.LEFT)
        self.search_var = tk.StringVar()
        tk.Entry(search_frame, textvariable=self.search_var, width=24).pack(side=tk.LEFT, padx=6)
        tk.Button(search_frame, text="Go", command=self._on_search).pack(side=tk.LEFT)
        tk.Button(search_frame, text="Reset", command=self.refresh).pack(side=tk.LEFT, padx=(6, 0))

        # Table
        cols = ("id", "name", "brand", "price", "stock")
        self.tree = ttk.Treeview(self, columns=cols, show="headings", height=10)
        for c in cols:
            self.tree.heading(c, text=c.capitalize())
        self.tree.column("id", width=50, anchor="center")
        self.tree.column("name", width=180)
        self.tree.column("brand", width=120)
        self.tree.column("price", width=80, anchor="e")
        self.tree.column("stock", width=70, anchor="center")
        self.tree.grid(row=1, column=0, columnspan=2, sticky="nsew", padx=8)

        self.tree.bind("<<TreeviewSelect>>", self._on_select)

        # Form
        form = tk.LabelFrame(self, text="Item Details")
        form.grid(row=2, column=0, columnspan=2, sticky="ew", padx=8, pady=6)
        for i in range(4):
            form.columnconfigure(i, weight=1)

        tk.Label(form, text="Name").grid(row=0, column=0, sticky="e", padx=6, pady=4)
        tk.Label(form, text="Brand").grid(row=0, column=1, sticky="e", padx=6, pady=4)
        tk.Label(form, text="Price").grid(row=0, column=2, sticky="e", padx=6, pady=4)
        tk.Label(form, text="Stock").grid(row=0, column=3, sticky="e", padx=6, pady=4)

        self.name_var = tk.StringVar()
        self.brand_var = tk.StringVar()
        self.price_var = tk.StringVar()
        self.stock_var = tk.StringVar()

        tk.Entry(form, textvariable=self.name_var).grid(row=1, column=0, sticky="ew", padx=6, pady=4)
        tk.Entry(form, textvariable=self.brand_var).grid(row=1, column=1, sticky="ew", padx=6, pady=4)
        tk.Entry(form, textvariable=self.price_var).grid(row=1, column=2, sticky="ew", padx=6, pady=4)
        tk.Entry(form, textvariable=self.stock_var).grid(row=1, column=3, sticky="ew", padx=6, pady=4)

        btns = tk.Frame(form)
        btns.grid(row=2, column=0, columnspan=4, sticky="e", padx=6, pady=6)
        tk.Button(btns, text="Add", command=self._on_add).pack(side=tk.LEFT)
        tk.Button(btns, text="Update", command=self._on_update).pack(side=tk.LEFT, padx=6)
        tk.Button(btns, text="Delete", command=self._on_delete).pack(side=tk.LEFT)
        tk.Button(btns, text="Clear", command=self._clear_form).pack(side=tk.LEFT, padx=6)

    # --- handlers ---
    def _on_search(self) -> None:
        term = self.search_var.get().strip()
        if not term:
            self.refresh()
            return
        rows = self.search(term)
        self._load(rows)

    def _on_select(self, _e=None) -> None:
        sel = self.tree.selection()
        if not sel:
            return
        item = self.tree.item(sel[0])
        row = item.get("values")
        if not row:
            return
        self.selected_id = int(row[0])
        self.name_var.set(str(row[1]))
        self.brand_var.set(str(row[2] or ""))
        self.price_var.set(str(row[3]))
        self.stock_var.set(str(row[4]))

    def _on_add(self) -> None:
        try:
            name = self.name_var.get().strip()
            brand = self.brand_var.get().strip()
            price = float(self.price_var.get())
            stock = int(self.stock_var.get())
            if not name:
                raise ValueError("Name required")
            new_id = self.add(name, brand, price, stock)
            self.refresh()
            self._select_row_by_id(new_id)
        except Exception as ex:  # Simple error feedback
            messagebox.showerror("Add Failed", str(ex))

    def _on_update(self) -> None:
        if self.selected_id is None:
            messagebox.showinfo("Select", "Select a row to update")
            return
        try:
            name = self.name_var.get().strip()
            brand = self.brand_var.get().strip()
            price = float(self.price_var.get())
            stock = int(self.stock_var.get())
            if not name:
                raise ValueError("Name required")
            self.update(self.selected_id, name, brand, price, stock)
            self.refresh()
            self._select_row_by_id(self.selected_id)
        except Exception as ex:
            messagebox.showerror("Update Failed", str(ex))

    def _on_delete(self) -> None:
        if self.selected_id is None:
            messagebox.showinfo("Select", "Select a row to delete")
            return
        if not messagebox.askyesno("Confirm", "Delete selected item?"):
            return
        try:
            self.delete(self.selected_id)
            self.refresh()
            self._clear_form()
        except Exception as ex:
            messagebox.showerror("Delete Failed", str(ex))

    # --- utilities ---
    def _load(self, rows: List[Tuple[Any, ...]]) -> None:
        for r in self.tree.get_children():
            self.tree.delete(r)
        for row in rows:
            self.tree.insert("", tk.END, values=row)

    def refresh(self) -> None:
        self.selected_id = None
        rows = self.fetch_all()
        self._load(rows)

    def _clear_form(self) -> None:
        self.selected_id = None
        self.name_var.set("")
        self.brand_var.set("")
        self.price_var.set("")
        self.stock_var.set("")

    def _select_row_by_id(self, pid: int) -> None:
        for iid in self.tree.get_children():
            vals = self.tree.item(iid).get("values")
            if vals and int(vals[0]) == int(pid):
                self.tree.selection_set(iid)
                self.tree.see(iid)
                break