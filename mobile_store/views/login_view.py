import tkinter as tk
from tkinter import messagebox
from typing import Callable


class LoginView(tk.Frame):
    """Simple login screen.

    Calls on_success() when credentials are valid.
    """

    def __init__(self, master: tk.Tk, on_login: Callable[[str, str], bool], on_success: Callable[[], None]):
        super().__init__(master)
        self.on_login = on_login
        self.on_success = on_success
        self._build()

    def _build(self) -> None:
        self.columnconfigure(1, weight=1)

        title = tk.Label(self, text="Mobile Store - Login", font=("Segoe UI", 14, "bold"))
        title.grid(row=0, column=0, columnspan=2, pady=(12, 8))

        tk.Label(self, text="Username:").grid(row=1, column=0, sticky="e", padx=6, pady=4)
        tk.Label(self, text="Password:").grid(row=2, column=0, sticky="e", padx=6, pady=4)

        self.username_var = tk.StringVar()
        self.password_var = tk.StringVar()

        user_entry = tk.Entry(self, textvariable=self.username_var)
        pass_entry = tk.Entry(self, textvariable=self.password_var, show="*")
        user_entry.grid(row=1, column=1, sticky="ew", padx=6, pady=4)
        pass_entry.grid(row=2, column=1, sticky="ew", padx=6, pady=4)

        login_btn = tk.Button(self, text="Login", command=self._try_login)
        login_btn.grid(row=3, column=0, columnspan=2, pady=(8, 12))

        # Convenience: Enter triggers login
        pass_entry.bind("<Return>", lambda _e: self._try_login())

    def _try_login(self) -> None:
        user = self.username_var.get().strip()
        pwd = self.password_var.get().strip()
        if not user or not pwd:
            messagebox.showwarning("Missing", "Please enter username and password")
            return
        if self.on_login(user, pwd):
            self.on_success()
        else:
            messagebox.showerror("Login Failed", "Invalid credentials. Try admin/admin")