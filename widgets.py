"""
widgets.py
==========
Lightweight factory functions that produce styled Tkinter widgets
consistent with the application's dark theme.

Functions
---------
make_frame(parent, **kw)
make_label(parent, text, ...)
make_button(parent, text, cmd, ...)
make_section(parent, title) → inner Frame
"""

import tkinter as tk
from constants import BG2, BG3, ACCENT, FG, FG2, BTN_FG


def make_frame(parent, **kw) -> tk.Frame:
    """Return a tk.Frame using the panel background colour."""
    return tk.Frame(parent, bg=BG2, **kw)


def make_label(parent, text: str, fg=FG, font=None, **kw) -> tk.Label:
    """Return a label that inherits its background from *parent*."""
    return tk.Label(
        parent, text=text,
        bg=parent["bg"], fg=fg,
        font=font or ("Segoe UI", 9),
        **kw,
    )


def make_button(parent, text: str, cmd, color=ACCENT, **kw) -> tk.Button:
    """Return a flat, coloured action button."""
    return tk.Button(
        parent, text=text, command=cmd,
        bg=color, fg=BTN_FG,
        activebackground=color, activeforeground=BTN_FG,
        relief="flat",
        font=("Segoe UI", 9, "bold"),
        cursor="hand2",
        padx=10, pady=4,
        **kw,
    )


def make_section(parent, title: str) -> tk.Frame:
    """
    Create a visually distinct section block.

    Packs a title bar and an inner frame into *parent* and returns the
    inner frame so callers can add their own widgets.
    """
    outer = make_frame(parent)
    outer.pack(fill="x", padx=6, pady=(6, 0))

    tk.Label(
        outer, text=f"  {title}  ",
        bg=BG3, fg=ACCENT,
        font=("Segoe UI", 9, "bold"),
        padx=4, pady=2,
    ).pack(anchor="w")

    inner = make_frame(outer)
    inner.pack(fill="both", padx=2, pady=2)
    return inner
