# utils/theme.py
"""
Mostly contains the colors for the theme and the functions to apply the theme. Sound like CSS enough.
"""

import tkinter as tk
from tkinter import ttk

PALETTE = {
    "bg": "#0b1220",
    "card": "#111827",
    "border": "#1f2937",
    "accent": "#3b82f6",
    "text": "#e5e7eb",
    "muted": "#9ca3af",
    "positive": "#22c55e",
    "negative": "#ef4444",
}


def apply_dark_theme(root):
    style = ttk.Style(root)
    style.theme_use("clam")

    root.configure(background=PALETTE["bg"])

    style.configure("TFrame", background=PALETTE["bg"])
    style.configure(
        "Card.TFrame",
        background=PALETTE["card"],
        relief="raised",
        borderwidth=1,
    )
    style.configure(
        "TLabel",
        background=PALETTE["card"],
        foreground=PALETTE["text"],
    )
    style.configure(
        "Title.TLabel",
        font=("Arial", 12, "bold"),
        background=PALETTE["card"],
        foreground=PALETTE["text"],
    )
    style.configure(
        "TCheckbutton",
        background=PALETTE["card"],
        foreground=PALETTE["text"],
        padding=6,
    )
    style.configure("TButton", padding=6, background=PALETTE["card"])
    style.configure(
        "Treeview",
        background="#0b0b0b",
        fieldbackground="#0b0b0b",
        foreground=PALETTE["text"],
        bordercolor=PALETTE["border"],
        rowheight=22,
    )
    style.configure(
        "Treeview.Heading",
        background=PALETTE["border"],
        foreground=PALETTE["text"],
        relief="flat",
        padding=4,
    )


def accent_for_symbol(symbol, default="#3b82f6"):
    from config import SYMBOL_ACCENTS

    return SYMBOL_ACCENTS.get(symbol.upper(), default)
