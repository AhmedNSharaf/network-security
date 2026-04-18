"""
prga_panel.py
=============
PRGAPanel – visualises the RC4 Pseudo-Random Generation Algorithm.

Displays a Treeview table with columns:
    Char | ASCII | Keystream | XOR Result | Cipher Char

The currently active row is highlighted in blue.
"""

import tkinter as tk
from tkinter import ttk

from app_state import AppState
from constants import (
    BG2, BG3, ACCENT, ACCENT2, ACCENT3, ACCENT4,
    FG, FG2, MONO, MONO_SM, HEADING,
)
from widgets import make_frame, make_label


class PRGAPanel:
    """
    Visualises the Pseudo-Random Generation Algorithm.

    Call ``load()`` after encryption to populate the table from the
    pre-computed PRGA steps stored in *AppState*.
    """

    # Column identifiers shown in the Treeview header
    COLS = ("Char", "ASCII", "Keystream", "XOR", "Cipher Char")

    def __init__(self, parent: tk.Widget, state: AppState):
        self.state    = state
        self._row_ids: list[str] = []

        # ── outer frame ──────────────────────────────────────────────────────
        self.frame = make_frame(parent)
        self.frame.pack(fill="both", expand=True, padx=6, pady=6)

        # section title bar
        hdr = tk.Frame(self.frame, bg=BG3)
        hdr.pack(fill="x", pady=(0, 4))
        tk.Label(hdr, text="PRGA  ·  Pseudo-Random Generation Algorithm",
                 bg=BG3, fg=ACCENT2, font=HEADING).pack(side="left", padx=6)

        # ── i / j / k labels ─────────────────────────────────────────────────
        ij_row = tk.Frame(self.frame, bg=BG2)
        ij_row.pack(fill="x")
        self.lbl_i = make_label(ij_row, "i = —", fg=ACCENT4, font=MONO)
        self.lbl_j = make_label(ij_row, "j = —", fg=ACCENT3, font=MONO)
        self.lbl_k = make_label(ij_row, "k = —", fg=ACCENT2, font=MONO)
        for w in (self.lbl_i, self.lbl_j, self.lbl_k):
            w.pack(side="left", padx=8)

        # ── Treeview table ───────────────────────────────────────────────────
        self._configure_style()

        tree_frame = tk.Frame(self.frame, bg=BG2)
        tree_frame.pack(fill="both", expand=True, pady=4)

        self.tree = ttk.Treeview(tree_frame, columns=self.COLS,
                                  show="headings", style="RC4.Treeview",
                                  height=10)
        col_widths = [60, 70, 90, 110, 90]
        for col, width in zip(self.COLS, col_widths):
            self.tree.heading(col, text=col)
            self.tree.column(col, width=width, anchor="center")

        vsb = ttk.Scrollbar(tree_frame, orient="vertical",
                             command=self.tree.yview)
        self.tree.configure(yscrollcommand=vsb.set)
        vsb.pack(side="right", fill="y")
        self.tree.pack(side="left", fill="both", expand=True)

        # Row highlight tags
        self.tree.tag_configure("active", background="#1f6feb", foreground="#ffffff")
        self.tree.tag_configure("done",   background=BG3,       foreground=FG2)

    # ── style ─────────────────────────────────────────────────────────────────

    @staticmethod
    def _configure_style():
        """Apply dark-theme styling to the Treeview widget."""
        style = ttk.Style()
        style.theme_use("default")
        style.configure(
            "RC4.Treeview",
            background=BG3, foreground=FG,
            fieldbackground=BG3, rowheight=22,
            font=("Consolas", 8),
        )
        style.configure(
            "RC4.Treeview.Heading",
            background=BG2, foreground=ACCENT,
            font=("Segoe UI", 9, "bold"), relief="flat",
        )
        style.map("RC4.Treeview", background=[("selected", "#1f6feb")])

    # ── public API ────────────────────────────────────────────────────────────

    def load(self):
        """
        Populate the table from AppState's pre-computed PRGA steps.
        The first row is automatically highlighted.
        """
        self.tree.delete(*self.tree.get_children())
        self._row_ids = []

        pt    = self.state.plaintext
        ct    = self.state.ciphertext
        steps = self.state.prga_steps

        for n, (i, j, k, _) in enumerate(steps):
            pb   = pt[n]
            cb   = ct[n]
            # Use a safe text representation for non-printable bytes
            pch  = chr(pb) if 32 <= pb < 127 else f"\\x{pb:02x}"
            cch  = chr(cb) if 32 <= cb < 127 else f"\\x{cb:02x}"
            xor_s = f"{pb} ⊕ {k} = {cb}"
            rid = self.tree.insert(
                "", "end",
                values=(pch, pb, k, xor_s, cch),
                tags=("done",),
            )
            self._row_ids.append(rid)

        # Highlight and scroll to first row
        if self._row_ids:
            self._highlight(0)

        # Sync i / j / k labels with the first step
        if steps:
            i, j, k, _ = steps[0]
            self.lbl_i.configure(text=f"i = {i}")
            self.lbl_j.configure(text=f"j = {j}")
            self.lbl_k.configure(text=f"k = {k}")

    def highlight_row(self, n: int):
        """Highlight row *n* (0-based) and update i/j/k labels."""
        if 0 <= n < len(self._row_ids):
            self._highlight(n)

    def reset_display(self):
        """Clear the table and reset labels."""
        self.tree.delete(*self.tree.get_children())
        self._row_ids = []
        self.lbl_i.configure(text="i = —")
        self.lbl_j.configure(text="j = —")
        self.lbl_k.configure(text="k = —")

    # ── internal ──────────────────────────────────────────────────────────────

    def _highlight(self, n: int):
        """Mark row *n* as active and all others as done."""
        for r in self._row_ids:
            self.tree.item(r, tags=("done",))
        self.tree.item(self._row_ids[n], tags=("active",))
        self.tree.see(self._row_ids[n])

        i, j, k, _ = self.state.prga_steps[n]
        self.lbl_i.configure(text=f"i = {i}")
        self.lbl_j.configure(text=f"j = {j}")
        self.lbl_k.configure(text=f"k = {k}")
