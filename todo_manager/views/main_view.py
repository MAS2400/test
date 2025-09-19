import tkinter as tk
from tkinter import ttk, messagebox
from typing import Callable


class DashboardView(tk.Frame):
    def __init__(self, master: tk.Misc, total_tasks: Callable[[], int], total_completed: Callable[[], int]):
        super().__init__(master)
        self._tt = total_tasks; self._tc = total_completed
        self._build(); self.refresh()
    def _build(self):
        self.columnconfigure(0, weight=1); self.columnconfigure(1, weight=1)
        tk.Label(self, text="Dashboard", font=("Segoe UI", 12, "bold")).grid(row=0, column=0, columnspan=2, sticky="w", padx=8, pady=8)
        self.tv = tk.StringVar(value="0"); self.cv = tk.StringVar(value="0")
        a = ttk.LabelFrame(self, text="Total Tasks"); a.grid(row=1, column=0, sticky="nsew", padx=8, pady=8)
        tk.Label(a, textvariable=self.tv, font=("Segoe UI", 18, "bold")).pack(padx=16, pady=16)
        b = ttk.LabelFrame(self, text="Completed Tasks"); b.grid(row=1, column=1, sticky="nsew", padx=8, pady=8)
        tk.Label(b, textvariable=self.cv, font=("Segoe UI", 18, "bold")).pack(padx=16, pady=16)
        tk.Button(self, text="Refresh", command=self.refresh).grid(row=2, column=1, sticky="e", padx=8, pady=(0,8))
    def refresh(self):
        try: self.tv.set(str(self._tt())); self.cv.set(str(self._tc()))
        except Exception: self.tv.set("-"); self.cv.set("-")


class TasksView(tk.Frame):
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
        tk.Label(self, text="Tasks", font=("Segoe UI", 12, "bold")).grid(row=0, column=0, sticky="w", padx=8, pady=6)
        sf = tk.Frame(self); sf.grid(row=0, column=1, sticky="e", padx=8)
        tk.Label(sf, text="Search:").pack(side=tk.LEFT)
        self.search_var = tk.StringVar(); tk.Entry(sf, textvariable=self.search_var, width=24).pack(side=tk.LEFT, padx=6)
        tk.Button(sf, text="Go", command=self._on_search).pack(side=tk.LEFT); tk.Button(sf, text="Reset", command=self.refresh).pack(side=tk.LEFT, padx=(6,0))
        cols = ("id", "title", "description", "status", "created_at")
        self.tree = ttk.Treeview(self, columns=cols, show="headings", height=10)
        for c in cols: self.tree.heading(c, text=c.capitalize())
        self.tree.column("id", width=50, anchor="center"); self.tree.column("title", width=200)
        self.tree.column("description", width=240); self.tree.column("status", width=100, anchor="center"); self.tree.column("created_at", width=160)
        self.tree.grid(row=1, column=0, columnspan=2, sticky="nsew", padx=8)
        self.tree.bind("<<TreeviewSelect>>", self._on_select)
        form = tk.LabelFrame(self, text="Task Details"); form.grid(row=2, column=0, columnspan=2, sticky="ew", padx=8, pady=6)
        for i in range(4): form.columnconfigure(i, weight=1)
        tk.Label(form, text="Title").grid(row=0, column=0, padx=6, pady=4)
        tk.Label(form, text="Description").grid(row=0, column=1, padx=6, pady=4)
        tk.Label(form, text="Status").grid(row=0, column=2, padx=6, pady=4)
        self.title = tk.StringVar(); self.desc = tk.StringVar(); self.status = tk.StringVar(value="pending")
        tk.Entry(form, textvariable=self.title).grid(row=1, column=0, sticky="ew", padx=6, pady=4)
        tk.Entry(form, textvariable=self.desc).grid(row=1, column=1, sticky="ew", padx=6, pady=4)
        status_box = ttk.Combobox(form, textvariable=self.status, values=["pending", "in-progress", "done"], state="readonly", width=15)
        status_box.grid(row=1, column=2, sticky="ew", padx=6, pady=4)
        btns = tk.Frame(form); btns.grid(row=2, column=0, columnspan=4, sticky="e", padx=6, pady=6)
        tk.Button(btns, text="Add", command=self._on_add).pack(side=tk.LEFT)
        tk.Button(btns, text="Update", command=self._on_update).pack(side=tk.LEFT, padx=6)
        tk.Button(btns, text="Delete", command=self._on_delete).pack(side=tk.LEFT)
        tk.Button(btns, text="Clear", command=self._clear).pack(side=tk.LEFT, padx=6)
    def _on_search(self):
        term = self.search_var.get().strip(); rows = self.search(term) if term else self.fetch_all(); self._load(rows)
    def _on_select(self, _e=None):
        sel = self.tree.selection();
        if not sel: return
        vals = self.tree.item(sel[0]).get("values") or []
        if not vals: return
        self.selected_id = int(vals[0])
        self.title.set(vals[1]); self.desc.set(vals[2]); self.status.set(vals[3])
    def _on_add(self):
        try:
            title = self.title.get().strip(); desc = self.desc.get().strip(); status = self.status.get().strip() or "pending"
            if not title: raise ValueError("Title required")
            new_id = self.add(title, desc, status)
            self.refresh(); self._select_by_id(new_id)
        except Exception as ex: messagebox.showerror("Add Failed", str(ex))
    def _on_update(self):
        if self.selected_id is None: messagebox.showinfo("Select", "Select a row to update"); return
        try:
            title = self.title.get().strip(); desc = self.desc.get().strip(); status = self.status.get().strip()
            if not title: raise ValueError("Title required")
            self.update(self.selected_id, title, desc, status)
            self.refresh(); self._select_by_id(self.selected_id)
        except Exception as ex: messagebox.showerror("Update Failed", str(ex))
    def _on_delete(self):
        if self.selected_id is None: messagebox.showinfo("Select", "Select a row to delete"); return
        if not messagebox.askyesno("Confirm", "Delete selected task?"): return
        try: self.delete(self.selected_id); self.refresh(); self._clear()
        except Exception as ex: messagebox.showerror("Delete Failed", str(ex))
    def _load(self, rows):
        for r in self.tree.get_children(): self.tree.delete(r)
        for row in rows: self.tree.insert("", tk.END, values=row)
    def refresh(self):
        self.selected_id = None; self._load(self.fetch_all())
    def _clear(self):
        self.selected_id = None; self.title.set(""); self.desc.set(""); self.status.set("pending")
    def _select_by_id(self, tid: int):
        for iid in self.tree.get_children():
            vals = self.tree.item(iid).get("values")
            if vals and int(vals[0]) == int(tid): self.tree.selection_set(iid); self.tree.see(iid); break


class MainView(tk.Frame):
    def __init__(self, master: tk.Misc, tasks_deps: dict, dashboard_deps: dict, on_logout: Callable[[], None]):
        super().__init__(master)
        self.on_logout = on_logout; self._build(tasks_deps, dashboard_deps)
    def _build(self, tasks_deps: dict, dashboard_deps: dict):
        header = tk.Frame(self); header.pack(fill=tk.X)
        tk.Label(header, text="To-Do Manager", font=("Segoe UI", 14, "bold")).pack(side=tk.LEFT, padx=8, pady=6)
        tk.Button(header, text="Logout", command=self.on_logout).pack(side=tk.RIGHT, padx=8)
        nb = ttk.Notebook(self); nb.pack(fill=tk.BOTH, expand=True)
        dash = DashboardView(nb, total_tasks=dashboard_deps["total_tasks"], total_completed=dashboard_deps["total_completed"]) ; nb.add(dash, text="Dashboard")
        tasks = TasksView(nb,
                          fetch_all=tasks_deps["fetch_all"],
                          search=tasks_deps["search"],
                          add=tasks_deps["add"],
                          update=tasks_deps["update"],
                          delete=tasks_deps["delete"]) ; nb.add(tasks, text="Tasks")