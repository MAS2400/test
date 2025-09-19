import tkinter as tk
from tkinter import ttk, messagebox
from typing import Callable
from .views_common import build_search_bar


class DashboardView(tk.Frame):
    def __init__(self, master: tk.Misc, total_books: Callable[[], int], total_borrowed: Callable[[], int]):
        super().__init__(master)
        self._total_books = total_books
        self._total_borrowed = total_borrowed
        self._build(); self.refresh()

    def _build(self):
        self.columnconfigure(0, weight=1); self.columnconfigure(1, weight=1)
        tk.Label(self, text="Dashboard", font=("Segoe UI", 12, "bold")).grid(row=0, column=0, columnspan=2, sticky="w", padx=8, pady=8)
        self.books_var = tk.StringVar(value="0"); self.borrows_var = tk.StringVar(value="0")
        lf1 = ttk.LabelFrame(self, text="Total Books"); lf1.grid(row=1, column=0, sticky="nsew", padx=8, pady=8)
        tk.Label(lf1, textvariable=self.books_var, font=("Segoe UI", 18, "bold")).pack(padx=16, pady=16)
        lf2 = ttk.LabelFrame(self, text="Total Borrowed"); lf2.grid(row=1, column=1, sticky="nsew", padx=8, pady=8)
        tk.Label(lf2, textvariable=self.borrows_var, font=("Segoe UI", 18, "bold")).pack(padx=16, pady=16)
        tk.Button(self, text="Refresh", command=self.refresh).grid(row=2, column=1, sticky="e", padx=8, pady=(0,8))

    def refresh(self):
        try:
            self.books_var.set(str(self._total_books()))
            self.borrows_var.set(str(self._total_borrowed()))
        except Exception:
            self.books_var.set("-"); self.borrows_var.set("-")


class BooksView(tk.Frame):
    def __init__(self, master: tk.Misc,
                 fetch_all: Callable,
                 search: Callable[[str], list],
                 add: Callable,
                 update: Callable,
                 delete: Callable):
        super().__init__(master)
        self.fetch_all = fetch_all; self.search = search; self.add = add; self.update = update; self.delete = delete
        self.selected_id = None
        self._build(); self.refresh()

    def _build(self):
        self.rowconfigure(1, weight=1); self.columnconfigure(0, weight=1)
        tk.Label(self, text="Books", font=("Segoe UI", 12, "bold")).grid(row=0, column=0, sticky="w", padx=8, pady=6)
        sf, self.search_var = build_search_bar(self, self._on_search, self.refresh)
        sf.grid(row=0, column=1, sticky="e", padx=8)
        cols = ("id", "title", "author", "year", "copies")
        self.tree = ttk.Treeview(self, columns=cols, show="headings", height=10)
        for c in cols: self.tree.heading(c, text=c.capitalize())
        self.tree.column("id", width=50, anchor="center")
        self.tree.column("title", width=200)
        self.tree.column("author", width=150)
        self.tree.column("year", width=70, anchor="center")
        self.tree.column("copies", width=70, anchor="center")
        self.tree.grid(row=1, column=0, columnspan=2, sticky="nsew", padx=8)
        self.tree.bind("<<TreeviewSelect>>", self._on_select)
        form = tk.LabelFrame(self, text="Book Details")
        form.grid(row=2, column=0, columnspan=2, sticky="ew", padx=8, pady=6)
        for i in range(4): form.columnconfigure(i, weight=1)
        tk.Label(form, text="Title").grid(row=0, column=0, padx=6, pady=4)
        tk.Label(form, text="Author").grid(row=0, column=1, padx=6, pady=4)
        tk.Label(form, text="Year").grid(row=0, column=2, padx=6, pady=4)
        tk.Label(form, text="Copies").grid(row=0, column=3, padx=6, pady=4)
        self.title_var = tk.StringVar(); self.author_var = tk.StringVar(); self.year_var = tk.StringVar(); self.copies_var = tk.StringVar()
        tk.Entry(form, textvariable=self.title_var).grid(row=1, column=0, sticky="ew", padx=6, pady=4)
        tk.Entry(form, textvariable=self.author_var).grid(row=1, column=1, sticky="ew", padx=6, pady=4)
        tk.Entry(form, textvariable=self.year_var).grid(row=1, column=2, sticky="ew", padx=6, pady=4)
        tk.Entry(form, textvariable=self.copies_var).grid(row=1, column=3, sticky="ew", padx=6, pady=4)
        btns = tk.Frame(form); btns.grid(row=2, column=0, columnspan=4, sticky="e", padx=6, pady=6)
        tk.Button(btns, text="Add", command=self._on_add).pack(side=tk.LEFT)
        tk.Button(btns, text="Update", command=self._on_update).pack(side=tk.LEFT, padx=6)
        tk.Button(btns, text="Delete", command=self._on_delete).pack(side=tk.LEFT)
        tk.Button(btns, text="Clear", command=self._clear).pack(side=tk.LEFT, padx=6)

    def _on_search(self, term: str):
        rows = self.search(term) if term.strip() else self.fetch_all()
        self._load(rows)

    def _on_select(self, _e=None):
        sel = self.tree.selection();
        if not sel: return
        vals = self.tree.item(sel[0]).get("values") or []
        if not vals: return
        self.selected_id = int(vals[0])
        self.title_var.set(vals[1]); self.author_var.set(vals[2]); self.year_var.set(str(vals[3])); self.copies_var.set(str(vals[4]))

    def _on_add(self):
        try:
            title = self.title_var.get().strip(); author = self.author_var.get().strip()
            year = int(self.year_var.get()); copies = int(self.copies_var.get())
            if not title or not author: raise ValueError("Title and Author required")
            new_id = self.add(title, author, year, copies)
            self.refresh(); self._select_by_id(new_id)
        except Exception as ex:
            messagebox.showerror("Add Failed", str(ex))

    def _on_update(self):
        if self.selected_id is None:
            messagebox.showinfo("Select", "Select a row to update"); return
        try:
            title = self.title_var.get().strip(); author = self.author_var.get().strip()
            year = int(self.year_var.get()); copies = int(self.copies_var.get())
            if not title or not author: raise ValueError("Title and Author required")
            self.update(self.selected_id, title, author, year, copies)
            self.refresh(); self._select_by_id(self.selected_id)
        except Exception as ex:
            messagebox.showerror("Update Failed", str(ex))

    def _on_delete(self):
        if self.selected_id is None:
            messagebox.showinfo("Select", "Select a row to delete"); return
        if not messagebox.askyesno("Confirm", "Delete selected book?"): return
        try:
            self.delete(self.selected_id); self.refresh(); self._clear()
        except Exception as ex:
            messagebox.showerror("Delete Failed", str(ex))

    def _load(self, rows):
        for r in self.tree.get_children(): self.tree.delete(r)
        for row in rows: self.tree.insert("", tk.END, values=row)

    def refresh(self):
        self.selected_id = None; self._load(self.fetch_all())

    def _clear(self):
        self.selected_id = None
        self.title_var.set(""); self.author_var.set(""); self.year_var.set(""); self.copies_var.set("")

    def _select_by_id(self, bid: int):
        for iid in self.tree.get_children():
            vals = self.tree.item(iid).get("values")
            if vals and int(vals[0]) == int(bid): self.tree.selection_set(iid); self.tree.see(iid); break


class MainView(tk.Frame):
    def __init__(self, master: tk.Misc, books_deps: dict, dashboard_deps: dict, on_logout: Callable[[], None]):
        super().__init__(master)
        self.on_logout = on_logout
        self._build(books_deps, dashboard_deps)

    def _build(self, books_deps: dict, dashboard_deps: dict):
        header = tk.Frame(self); header.pack(fill=tk.X)
        tk.Label(header, text="Library Manager", font=("Segoe UI", 14, "bold")).pack(side=tk.LEFT, padx=8, pady=6)
        tk.Button(header, text="Logout", command=self.on_logout).pack(side=tk.RIGHT, padx=8)
        nb = ttk.Notebook(self); nb.pack(fill=tk.BOTH, expand=True)
        dash = DashboardView(nb, total_books=dashboard_deps["total_books"], total_borrowed=dashboard_deps["total_borrowed"]) ; nb.add(dash, text="Dashboard")
        books = BooksView(nb,
                          fetch_all=books_deps["fetch_all"],
                          search=books_deps["search"],
                          add=books_deps["add"],
                          update=books_deps["update"],
                          delete=books_deps["delete"]) ; nb.add(books, text="Books")