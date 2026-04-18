"""
constants.py
============
Shared colour palette and font definitions for the RC4 Cipher Visualiser.
All other modules import from here so colours stay consistent.
"""

# ── Dark-theme colour palette ─────────────────────────────────────────────────
BG      = "#0d1117"   # window / root background
BG2     = "#161b22"   # panel background
BG3     = "#21262d"   # inner boxes / entry fields
ACCENT  = "#58a6ff"   # blue  – headings / active tab
ACCENT2 = "#3fb950"   # green – PRGA / encrypt
ACCENT3 = "#f78166"   # red   – swap highlights / RC4 column
ACCENT4 = "#d2a8ff"   # purple – KSA variable labels
FG      = "#e6edf3"   # primary text
FG2     = "#8b949e"   # dimmed / secondary text
BTN_FG  = "#ffffff"   # button foreground

# ── Font definitions ──────────────────────────────────────────────────────────
MONO    = ("Consolas", 9)
MONO_SM = ("Consolas", 8)
HEADING = ("Segoe UI", 10, "bold")
