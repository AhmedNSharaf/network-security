"""
comparison_panel.py
===================
ComparisonPanel – a static informational table comparing RC4 and AES
across six dimensions: Security, Speed, Key size, Type, Modern usage,
and IV / Nonce.
"""

import tkinter as tk

from constants import BG2, BG3, ACCENT, ACCENT2, ACCENT3, FG2, HEADING
from widgets import make_frame


# ── Comparison data ───────────────────────────────────────────────────────────
_DATA = [
    (
        "Security",
        "⚠ Broken – multiple vulnerabilities (BEAST, RC4 biases)",
        "✔ Secure – no known practical attacks (AES-256)",
    ),
    (
        "Speed",
        "Very fast – simple XOR with byte ops",
        "Fast with hardware AES-NI, slower in pure software",
    ),
    (
        "Key size",
        "1–256 bytes (typically 40–128 bit)",
        "128, 192, or 256 bits (fixed)",
    ),
    (
        "Type",
        "Stream cipher – processes one byte at a time",
        "Block cipher – 128-bit blocks",
    ),
    (
        "Modern usage",
        "❌ Deprecated; banned in TLS (RFC 7465)",
        "✔ AES-GCM is the standard in TLS 1.3, Wi-Fi, storage",
    ),
    (
        "IV / Nonce",
        "No built-in IV – must be handled externally",
        "Requires IV/nonce; GCM provides authentication too",
    ),
]


class ComparisonPanel:
    """
    Static comparison table: RC4 vs AES.

    Renders a grid with alternating row background colours for readability.
    All content is hard-coded – no AppState dependency needed.
    """

    def __init__(self, parent: tk.Widget):
        self.frame = make_frame(parent)
        self.frame.pack(fill="both", expand=True, padx=6, pady=4)

        # Section title bar
        hdr = tk.Frame(self.frame, bg=BG3)
        hdr.pack(fill="x")
        tk.Label(hdr, text="RC4  vs  AES  –  Comparison",
                 bg=BG3, fg=ACCENT, font=HEADING).pack(side="left", padx=6)

        # Build table
        tbl = tk.Frame(self.frame, bg=BG2)
        tbl.pack(fill="both", expand=True, padx=4, pady=4)

        # Header row
        headers = ("Property", "RC4",   "AES")
        colors  = (FG2,        ACCENT3, ACCENT2)
        for col, (header, color) in enumerate(zip(headers, colors)):
            width = 25 if col > 0 else 14
            tk.Label(
                tbl, text=header,
                bg=BG3, fg=color,
                font=("Segoe UI", 9, "bold"),
                width=width, anchor="w", padx=4,
            ).grid(row=0, column=col, sticky="ew", padx=1, pady=1)

        # Data rows with alternating background colours
        for r, (prop, rc4_val, aes_val) in enumerate(_DATA, start=1):
            bg = BG3 if r % 2 == 0 else "#1c2128"
            for col, (val, color) in enumerate(
                ((prop, FG2), (rc4_val, ACCENT3), (aes_val, ACCENT2))
            ):
                width = 25 if col > 0 else 14
                tk.Label(
                    tbl, text=val,
                    bg=bg, fg=color,
                    font=("Segoe UI", 8),
                    width=width, anchor="w", padx=4,
                    wraplength=280, justify="left",
                ).grid(row=r, column=col, sticky="ew", padx=1, pady=1)
