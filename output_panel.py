"""
output_panel.py
===============
OutputPanel – displays ciphertext as plain text, hexadecimal, binary,
and shows the elapsed encryption time.
"""

import tkinter as tk

from app_state import AppState
from constants import BG2, BG3, ACCENT, ACCENT2, FG, FG2, MONO_SM
from widgets import make_frame, make_label


class OutputPanel:
    """
    Renders the results of the last encryption / decryption in four formats:

    * Ciphertext (printable text, non-printables shown as '·')
    * Ciphertext (lowercase hex string)
    * Ciphertext (space-separated binary, first 32 bytes)
    * Elapsed time in milliseconds
    """

    def __init__(self, parent: tk.Widget, state: AppState):
        self.state = state
        self.frame = make_frame(parent)
        self.frame.pack(fill="x", padx=6, pady=4)

        # Thin separator line at the top of the panel
        tk.Frame(self.frame, bg=BG3, height=1).pack(fill="x")

        # Each row: (display label, attribute name for StringVar, text colour)
        rows = [
            ("Ciphertext (text)", "var_text", FG),
            ("Ciphertext (hex)",  "var_hex",  ACCENT),
            ("Ciphertext (bin)",  "var_bin",  ACCENT2),
            ("Time elapsed",      "var_time", FG2),
        ]
        for label, attr, color in rows:
            row = tk.Frame(self.frame, bg=BG2)
            row.pack(fill="x", padx=4, pady=1)

            make_label(row, f"{label}:", fg=FG2,
                       font=("Segoe UI", 9)).pack(side="left", padx=(4, 8))

            var = tk.StringVar(value="—")
            setattr(self, attr, var)    # e.g. self.var_hex = ...

            # Use a wrapping label so long values don't overflow
            tk.Label(
                row, textvariable=var,
                bg=BG2, fg=color,
                font=MONO_SM, anchor="w",
                wraplength=700,
            ).pack(side="left", fill="x", expand=True)

    # ── public API ────────────────────────────────────────────────────────────

    def update(self):
        """Refresh all four output fields from the current AppState."""
        ct = self.state.ciphertext

        # Replace non-printable bytes with a middle dot for text display
        text_repr = "".join(chr(b) if 32 <= b < 127 else "·" for b in ct)
        self.var_text.set(text_repr)

        # Full hex string
        self.var_hex.set(ct.hex())

        # Binary – limit to first 32 bytes to avoid runaway line length
        bin_str = " ".join(f"{b:08b}" for b in ct[:32])
        if len(ct) > 32:
            bin_str += " …"
        self.var_bin.set(bin_str)

        self.var_time.set(f"{self.state.elapsed_ms:.3f} ms")

    def reset_display(self):
        """Restore all fields to the placeholder dash."""
        for attr in ("var_text", "var_hex", "var_bin", "var_time"):
            getattr(self, attr).set("—")
