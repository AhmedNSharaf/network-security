"""
main_window.py
==============
MainWindow – root Tkinter window and top-level controller.

Layout
------
  Title bar (full width)
  ┌─────────────────────┬──────────────────────────────┐
  │  Left pane          │  Right pane (Notebook)        │
  │  ① Input            │  Tab: KSA                    │
  │  ② Output           │  Tab: PRGA                   │
  │  ③ Byte Frequency   │  Tab: RC4 vs AES             │
  └─────────────────────┴──────────────────────────────┘

Responsibilities
----------------
* Build and configure the root window.
* Instantiate and wire together all child panels.
* Handle Encrypt / Decrypt / Reset / Save button callbacks.
"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import time

from app_state import AppState
from rc4_engine import RC4Engine
from ksa_panel import KSAPanel
from prga_panel import PRGAPanel
from output_panel import OutputPanel
from histogram_panel import HistogramPanel
from comparison_panel import ComparisonPanel
from constants import BG, BG2, BG3, ACCENT, ACCENT2, FG, FG2
from widgets import make_frame, make_label, make_button, make_section


class MainWindow:
    """
    Root application window.

    Instantiate and then call ``run()`` to start the Tkinter event loop.
    """

    def __init__(self):
        self.state = AppState()
        self.root  = tk.Tk()
        self._configure_root()
        self._build_ui()

    # ── window configuration ──────────────────────────────────────────────────

    def _configure_root(self):
        """Set window title, size, colours, and ttk theme."""
        self.root.title("RC4 Cipher Visualizer")
        self.root.configure(bg=BG)
        self.root.geometry("1300x820")
        self.root.minsize(1000, 700)

        # Dark-them ttk styling used by Notebook and Treeview
        s = ttk.Style()
        s.theme_use("default")
        s.configure("TNotebook",      background=BG,  borderwidth=0)
        s.configure("TNotebook.Tab",  background=BG2, foreground=FG2,
                    padding=(12, 4), font=("Segoe UI", 9))
        s.map("TNotebook.Tab",
              background=[("selected", BG3)],
              foreground=[("selected", ACCENT)])

    # ── overall layout ────────────────────────────────────────────────────────

    def _build_ui(self):
        """Construct the full window layout."""
        self._build_title_bar()

        # Resizable split: left (inputs + outputs) and right (visualisation)
        panes = tk.PanedWindow(self.root, orient="horizontal",
                               bg=BG, sashwidth=4, sashrelief="flat")
        panes.pack(fill="both", expand=True, padx=4, pady=4)

        left  = tk.Frame(panes, bg=BG)
        right = tk.Frame(panes, bg=BG)
        panes.add(left,  minsize=480)
        panes.add(right, minsize=520)

        self._build_left(left)
        self._build_right(right)

    def _build_title_bar(self):
        """Add a branded title bar across the top of the window."""
        bar = tk.Frame(self.root, bg="#161b22", height=40)
        bar.pack(fill="x")
        tk.Label(bar, text="⬡  RC4 Cipher Visualizer",
                 bg="#161b22", fg=ACCENT,
                 font=("Segoe UI", 13, "bold")).pack(side="left", padx=14)
        tk.Label(bar, text="Educational · Interactive · Visual",
                 bg="#161b22", fg=FG2,
                 font=("Segoe UI", 9)).pack(side="left", padx=8)

    # ── left pane ─────────────────────────────────────────────────────────────

    def _build_left(self, parent: tk.Frame):
        """Input form, action buttons, output panel, and histogram."""

        # ── ① Input section ──────────────────────────────────────────────────
        inp = make_section(parent, "① Input")

        make_label(inp, "Plaintext:", fg=FG2).pack(anchor="w", padx=6)
        self.txt_plain = tk.Text(inp, height=4,
                                 bg=BG3, fg=FG, insertbackground=ACCENT,
                                 font=("Consolas", 10), relief="flat",
                                 padx=6, pady=4)
        self.txt_plain.pack(fill="x", padx=6, pady=(0, 6))

        make_label(inp, "Key:", fg=FG2).pack(anchor="w", padx=6)
        self.ent_key = tk.Entry(inp,
                                bg=BG3, fg=ACCENT2, insertbackground=ACCENT2,
                                font=("Consolas", 10), relief="flat")
        self.ent_key.pack(fill="x", padx=6, pady=(0, 6))
        self.ent_key.insert(0, "SecretKey")

        # Action buttons
        btn_row = tk.Frame(inp, bg=BG2)
        btn_row.pack(fill="x", padx=6, pady=(0, 6))
        make_button(btn_row, "🔒 Encrypt", self._encrypt, color="#238636").pack(
            side="left", padx=(0, 4))
        make_button(btn_row, "🔓 Decrypt", self._decrypt, color="#da3633").pack(
            side="left", padx=(0, 4))
        make_button(btn_row, "↺ Reset",    self._reset,   color="#6e7681").pack(
            side="left", padx=(0, 4))
        make_button(btn_row, "💾 Save",    self._save,    color="#388bfd").pack(
            side="left")

        # ── ② Output section ─────────────────────────────────────────────────
        out_sec = make_section(parent, "② Output")
        self.output_panel = OutputPanel(out_sec, self.state)

        # ── ③ Histogram section ───────────────────────────────────────────────
        hist_sec = make_section(parent, "③ Byte Frequency")
        self.hist_panel = HistogramPanel(hist_sec, self.state)

    # ── right pane ────────────────────────────────────────────────────────────

    def _build_right(self, parent: tk.Frame):
        """Tabbed notebook: KSA, PRGA, RC4 vs AES."""
        nb = ttk.Notebook(parent)
        nb.pack(fill="both", expand=True, padx=2, pady=2)

        # KSA tab
        ksa_tab = tk.Frame(nb, bg=BG)
        nb.add(ksa_tab, text="  KSA  ")
        self.ksa_panel = KSAPanel(ksa_tab, self.state)

        # PRGA tab
        prga_tab = tk.Frame(nb, bg=BG)
        nb.add(prga_tab, text="  PRGA  ")
        self.prga_panel = PRGAPanel(prga_tab, self.state)

        # Comparison tab
        cmp_tab = tk.Frame(nb, bg=BG)
        nb.add(cmp_tab, text="  RC4 vs AES  ")
        ComparisonPanel(cmp_tab)

    # ── crypto callbacks ──────────────────────────────────────────────────────

    def _run_crypto(self, mode: str):
        """
        Shared handler for both Encrypt and Decrypt buttons.

        Parameters
        ----------
        mode : str   ``'encrypt'`` or ``'decrypt'``
        """
        raw_text = self.txt_plain.get("1.0", "end").strip()
        raw_key  = self.ent_key.get().strip()

        # Input validation
        if not raw_text:
            messagebox.showwarning("Missing input", "Please enter some plaintext.")
            return
        if not raw_key:
            messagebox.showwarning("Missing key", "Please enter a key.")
            return

        # When decrypting the user may paste a hex string into the text box
        if mode == "decrypt":
            try:
                data = bytes.fromhex(raw_text)
            except ValueError:
                data = raw_text.encode("utf-8")
        else:
            data = raw_text.encode("utf-8")

        key = raw_key.encode("utf-8")

        # Time the RC4 operation
        t0     = time.perf_counter()
        result = RC4Engine.crypt(data, key)
        t1     = time.perf_counter()

        # Store results in shared state
        self.state.plaintext  = data
        self.state.key        = key
        self.state.ciphertext = result
        self.state.elapsed_ms = (t1 - t0) * 1000

        # Pre-compute visualisation steps
        self.state.ksa_steps  = list(RC4Engine.ksa_steps(key))
        self.state.final_S    = RC4Engine.ksa(key)
        self.state.prga_steps = list(RC4Engine.prga_steps(self.state.final_S, len(data)))

        # Refresh all panels
        self.output_panel.update()
        self.ksa_panel.load()
        self.prga_panel.load()
        self.hist_panel.update()

    def _encrypt(self):
        """Encrypt button callback."""
        self._run_crypto("encrypt")

    def _decrypt(self):
        """Decrypt button callback."""
        self._run_crypto("decrypt")

    # ── reset ─────────────────────────────────────────────────────────────────

    def _reset(self):
        """Clear all inputs, reset state, and blank every panel."""
        self.txt_plain.delete("1.0", "end")
        self.ent_key.delete(0, "end")
        self.ent_key.insert(0, "SecretKey")
        self.state.reset()
        self.output_panel.reset_display()
        self.ksa_panel.reset_display()
        self.prga_panel.reset_display()
        self.hist_panel.reset_display()

    # ── save ──────────────────────────────────────────────────────────────────

    def _save(self):
        """Save the current results to a user-chosen text file."""
        if not self.state.ciphertext:
            messagebox.showwarning("Nothing to save", "Run encryption first.")
            return

        path = filedialog.asksaveasfilename(
            defaultextension=".txt",
            filetypes=[("Text files", "*.txt"), ("All files", "*.*")],
            title="Save Results",
        )
        if not path:
            return  # user cancelled the dialog

        ct        = self.state.ciphertext
        text_repr = "".join(chr(b) if 32 <= b < 127 else "·" for b in ct)

        lines = [
            "RC4 Cipher Visualizer – Results",
            "=" * 50,
            f"Key        : {self.state.key.decode('utf-8', errors='replace')}",
            f"Plaintext  : {self.state.plaintext.decode('utf-8', errors='replace')}",
            f"Ciphertext : {text_repr}",
            f"Hex        : {ct.hex()}",
            f"Binary     : {' '.join(f'{b:08b}' for b in ct)}",
            f"Time       : {self.state.elapsed_ms:.3f} ms",
        ]
        with open(path, "w", encoding="utf-8") as fh:
            fh.write("\n".join(lines))
        messagebox.showinfo("Saved", f"Results saved to:\n{path}")

    # ── event loop ────────────────────────────────────────────────────────────

    def run(self):
        """Start the Tkinter event loop (blocks until the window is closed)."""
        self.root.mainloop()
