import tkinter as tk
from tkinter import messagebox, ttk


def build_search_bar(parent, on_search, on_reset):
    frame = tk.Frame(parent)
    tk.Label(frame, text="Search:").pack(side=tk.LEFT)
    entry_var = tk.StringVar()
    entry = tk.Entry(frame, textvariable=entry_var, width=24)
    entry.pack(side=tk.LEFT, padx=6)
    tk.Button(frame, text="Go", command=lambda: on_search(entry_var.get())).pack(side=tk.LEFT)
    tk.Button(frame, text="Reset", command=on_reset).pack(side=tk.LEFT, padx=(6, 0))
    return frame, entry_var