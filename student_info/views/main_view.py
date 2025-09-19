import tkinter as tk
from tkinter import ttk, messagebox
from typing import Callable


class DashboardView(tk.Frame):
    def __init__(self, master: tk.Misc, total_students: Callable[[], int], total_grades: Callable[[], int]):
        super().__init__(master)
        self._ts = total_students; self._tg = total_grades
        self._build(); self.refresh()
    def _build(self):
        self.columnconfigure(0, weight=1); self.columnconfigure(1, weight=1)
        tk.Label(self, text="Dashboard", font=("Segoe UI", 12, "bold")).grid(row=0, column=0, columnspan=2, sticky="w", padx=8, pady=8)
        self.sv = tk.StringVar(value="0"); self.gv = tk.StringVar(value="0")
        a = ttk.LabelFrame(self, text="Total Students"); a.grid(row=1, column=0, sticky="nsew", padx=8, pady=8)
        tk.Label(a, textvariable=self.sv, font=("Segoe UI", 18, "bold")).pack(padx=16, pady=16)
        b = ttk.LabelFrame(self, text="Distinct Grades"); b.grid(row=1, column=1, sticky="nsew", padx=8, pady=8)
        tk.Label(b, textvariable=self.gv, font=("Segoe UI", 18, "bold")).pack(padx=16, pady=16)
        tk.Button(self, text="Refresh", command=self.refresh).grid(row=2, column=1, sticky="e", padx=8, pady=(0,8))
    def refresh(self):
        try: self.sv.set(str(self._ts())); self.gv.set(str(self._tg()))
        except Exception: self.sv.set("-"); self.gv.set("-")


class StudentsView(tk.Frame):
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
        tk.Label(self, text="Students", font=("Segoe UI", 12, "bold")).grid(row=0, column=0, sticky="w", padx=8, pady=6)
        # Search
        sf = tk.Frame(self); sf.grid(row=0, column=1, sticky="e", padx=8)
        tk.Label(sf, text="Search:").pack(side=tk.LEFT)
        self.search_var = tk.StringVar(); tk.Entry(sf, textvariable=self.search_var, width=24).pack(side=tk.LEFT, padx=6)
        tk.Button(sf, text="Go", command=self._on_search).pack(side=tk.LEFT); tk.Button(sf, text="Reset", command=self.refresh).pack(side=tk.LEFT, padx=(6,0))
        # Table
        cols = ("id", "name", "roll_no", "grade", "age")
        self.tree = ttk.Treeview(self, columns=cols, show="headings", height=10)
        for c in cols: self.tree.heading(c, text=c.capitalize())
        self.tree.column("id", width=50, anchor="center"); self.tree.column("name", width=180)
        self.tree.column("roll_no", width=120); self.tree.column("grade", width=80, anchor="center"); self.tree.column("age", width=60, anchor="center")
        self.tree.grid(row=1, column=0, columnspan=2, sticky="nsew", padx=8)
        self.tree.bind("<<TreeviewSelect>>", self._on_select)
        # Form
        form = tk.LabelFrame(self, text="Student Details"); form.grid(row=2, column=0, columnspan=2, sticky="ew", padx=8, pady=6)
        for i in range(4): form.columnconfigure(i, weight=1)
        tk.Label(form, text="Name").grid(row=0, column=0, padx=6, pady=4)
        tk.Label(form, text="Roll No.").grid(row=0, column=1, padx=6, pady=4)
        tk.Label(form, text="Grade").grid(row=0, column=2, padx=6, pady=4)
        tk.Label(form, text="Age").grid(row=0, column=3, padx=6, pady=4)
        self.name = tk.StringVar(); self.roll = tk.StringVar(); self.grade = tk.StringVar(); self.age = tk.StringVar()
        tk.Entry(form, textvariable=self.name).grid(row=1, column=0, sticky="ew", padx=6, pady=4)
        tk.Entry(form, textvariable=self.roll).grid(row=1, column=1, sticky="ew", padx=6, pady=4)
        tk.Entry(form, textvariable=self.grade).grid(row=1, column=2, sticky="ew", padx=6, pady=4)
        tk.Entry(form, textvariable=self.age).grid(row=1, column=3, sticky="ew", padx=6, pady=4)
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
        self.name.set(vals[1]); self.roll.set(vals[2]); self.grade.set(vals[3]); self.age.set(str(vals[4]))
    def _on_add(self):
        try:
            name = self.name.get().strip(); roll = self.roll.get().strip(); grade = self.grade.get().strip(); age = int(self.age.get())
            if not name or not roll: raise ValueError("Name and Roll No. required")
            new_id = self.add(name, roll, grade, age)
            self.refresh(); self._select_by_id(new_id)
        except Exception as ex: messagebox.showerror("Add Failed", str(ex))
    def _on_update(self):
        if self.selected_id is None: messagebox.showinfo("Select", "Select a row to update"); return
        try:
            name = self.name.get().strip(); roll = self.roll.get().strip(); grade = self.grade.get().strip(); age = int(self.age.get())
            if not name or not roll: raise ValueError("Name and Roll No. required")
            self.update(self.selected_id, name, roll, grade, age)
            self.refresh(); self._select_by_id(self.selected_id)
        except Exception as ex: messagebox.showerror("Update Failed", str(ex))
    def _on_delete(self):
        if self.selected_id is None: messagebox.showinfo("Select", "Select a row to delete"); return
        if not messagebox.askyesno("Confirm", "Delete selected student?"): return
        try: self.delete(self.selected_id); self.refresh(); self._clear()
        except Exception as ex: messagebox.showerror("Delete Failed", str(ex))
    def _load(self, rows):
        for r in self.tree.get_children(): self.tree.delete(r)
        for row in rows: self.tree.insert("", tk.END, values=row)
    def refresh(self):
        self.selected_id = None; self._load(self.fetch_all())
    def _clear(self):
        self.selected_id = None; self.name.set(""); self.roll.set(""); self.grade.set(""); self.age.set("")
    def _select_by_id(self, sid: int):
        for iid in self.tree.get_children():
            vals = self.tree.item(iid).get("values")
            if vals and int(vals[0]) == int(sid): self.tree.selection_set(iid); self.tree.see(iid); break


class MainView(tk.Frame):
    def __init__(self, master: tk.Misc, students_deps: dict, dashboard_deps: dict, on_logout: Callable[[], None]):
        super().__init__(master)
        self.on_logout = on_logout; self._build(students_deps, dashboard_deps)
    def _build(self, students_deps: dict, dashboard_deps: dict):
        header = tk.Frame(self); header.pack(fill=tk.X)
        tk.Label(header, text="Student Info", font=("Segoe UI", 14, "bold")).pack(side=tk.LEFT, padx=8, pady=6)
        tk.Button(header, text="Logout", command=self.on_logout).pack(side=tk.RIGHT, padx=8)
        nb = ttk.Notebook(self); nb.pack(fill=tk.BOTH, expand=True)
        dash = DashboardView(nb, total_students=dashboard_deps["total_students"], total_grades=dashboard_deps["total_grades"]) ; nb.add(dash, text="Dashboard")
        stu = StudentsView(nb,
                           fetch_all=students_deps["fetch_all"],
                           search=students_deps["search"],
                           add=students_deps["add"],
                           update=students_deps["update"],
                           delete=students_deps["delete"]) ; nb.add(stu, text="Students")