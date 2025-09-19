import tkinter as tk
from tkinter import messagebox
from typing import Callable


class LoginView(tk.Frame):
    def __init__(self, master: tk.Misc, on_login: Callable[[str, str], bool], on_success: Callable[[], None]):
        super().__init__(master)
        self.on_login = on_login; self.on_success = on_success
        self._build()

    def _build(self):
        self.columnconfigure(1, weight=1)
        tk.Label(self, text="Student Info - Login", font=("Segoe UI", 14, "bold")).grid(row=0, column=0, columnspan=2, pady=(12,8))
        tk.Label(self, text="Username:").grid(row=1, column=0, sticky="e", padx=6, pady=4)
        tk.Label(self, text="Password:").grid(row=2, column=0, sticky="e", padx=6, pady=4)
        self.u = tk.StringVar(); self.p = tk.StringVar()
        ue = tk.Entry(self, textvariable=self.u); pe = tk.Entry(self, textvariable=self.p, show="*")
        ue.grid(row=1, column=1, sticky="ew", padx=6, pady=4)
        pe.grid(row=2, column=1, sticky="ew", padx=6, pady=4)
        tk.Button(self, text="Login", command=self._try).grid(row=3, column=0, columnspan=2, pady=(8,12))
        pe.bind("<Return>", lambda _e: self._try())

    def _try(self):
        u, p = self.u.get().strip(), self.p.get().strip()
        if not u or not p: messagebox.showwarning("Missing", "Please enter username and password"); return
        if self.on_login(u, p): self.on_success()
        else: messagebox.showerror("Login Failed", "Invalid credentials. Try admin/admin")