import tkinter as tk
from tkinter import messagebox
from typing import Callable


class LoginView(tk.Frame):
    def __init__(self, master: tk.Misc, on_login: Callable[[str, str], bool], on_success: Callable[[], None]):
        super().__init__(master)
        self.on_login = on_login
        self.on_success = on_success
        self._build()

    def _build(self) -> None:
        self.columnconfigure(1, weight=1)
        tk.Label(self, text="Library Manager - Login", font=("Segoe UI", 14, "bold")).grid(row=0, column=0, columnspan=2, pady=(12, 8))
        tk.Label(self, text="Username:").grid(row=1, column=0, sticky="e", padx=6, pady=4)
        tk.Label(self, text="Password:").grid(row=2, column=0, sticky="e", padx=6, pady=4)
        self.user_var = tk.StringVar(); self.pass_var = tk.StringVar()
        u = tk.Entry(self, textvariable=self.user_var); p = tk.Entry(self, textvariable=self.pass_var, show="*")
        u.grid(row=1, column=1, sticky="ew", padx=6, pady=4)
        p.grid(row=2, column=1, sticky="ew", padx=6, pady=4)
        tk.Button(self, text="Login", command=self._try_login).grid(row=3, column=0, columnspan=2, pady=(8, 12))
        p.bind("<Return>", lambda _e: self._try_login())

    def _try_login(self) -> None:
        u, p = self.user_var.get().strip(), self.pass_var.get().strip()
        if not u or not p:
            messagebox.showwarning("Missing", "Please enter username and password")
            return
        if self.on_login(u, p):
            self.on_success()
        else:
            messagebox.showerror("Login Failed", "Invalid credentials. Try admin/admin")