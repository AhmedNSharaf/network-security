"""
histogram_panel.py
==================
HistogramPanel – shows byte-frequency bar charts for plaintext and
ciphertext side by side using Matplotlib.

If Matplotlib is not installed the panel displays a polite warning instead
of crashing.
"""

import tkinter as tk

from app_state import AppState
from constants import BG2, BG3, ACCENT, ACCENT3, ACCENT4, FG2, HEADING
from widgets import make_frame, make_label

# ── optional Matplotlib import ────────────────────────────────────────────────
try:
    import matplotlib
    matplotlib.use("TkAgg")
    from matplotlib.figure import Figure
    from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
    HAS_MPL = True
except ImportError:
    HAS_MPL = False


class HistogramPanel:
    """
    Byte-frequency histogram panel.

    Two subplots are shown side by side:
      * Left  – plaintext byte distribution
      * Right – ciphertext byte distribution

    Ideally encrypted data should look uniformly distributed (flat histogram).
    """

    def __init__(self, parent: tk.Widget, state: AppState):
        self.state  = state
        self.canvas = None          # set when Matplotlib is available

        self.frame = make_frame(parent)
        self.frame.pack(fill="both", expand=True, padx=6, pady=4)

        # Section title bar
        hdr = tk.Frame(self.frame, bg=BG3)
        hdr.pack(fill="x")
        tk.Label(hdr, text="Byte Frequency Distribution",
                 bg=BG3, fg=ACCENT4, font=HEADING).pack(side="left", padx=6)

        if not HAS_MPL:
            make_label(
                self.frame,
                "matplotlib not installed – pip install matplotlib",
                fg=ACCENT3,
            ).pack(pady=20)
            return

        # Create the Matplotlib figure embedded in the Tkinter frame
        self.fig = Figure(figsize=(7, 2.4), dpi=90,
                         facecolor=BG2, tight_layout=True)
        self.ax1 = self.fig.add_subplot(121)
        self.ax2 = self.fig.add_subplot(122)
        self._style_ax(self.ax1, "Plaintext")
        self._style_ax(self.ax2, "Ciphertext")

        self.canvas = FigureCanvasTkAgg(self.fig, master=self.frame)
        self.canvas.get_tk_widget().pack(fill="both", expand=True)

    # ── public API ────────────────────────────────────────────────────────────

    def update(self):
        """Recompute and redraw both histograms from the current AppState."""
        if not HAS_MPL or self.canvas is None:
            return

        # Count occurrences of each byte value (0–255)
        pt_freq = [0] * 256
        ct_freq = [0] * 256
        for b in self.state.plaintext:
            pt_freq[b] += 1
        for b in self.state.ciphertext:
            ct_freq[b] += 1

        self.ax1.cla()
        self.ax2.cla()
        self._style_ax(self.ax1, "Plaintext")
        self._style_ax(self.ax2, "Ciphertext")

        x = list(range(256))
        self.ax1.bar(x, pt_freq, color=ACCENT,  width=1.0, linewidth=0)
        self.ax2.bar(x, ct_freq, color=ACCENT3, width=1.0, linewidth=0)
        self.canvas.draw()

    def reset_display(self):
        """Clear both charts."""
        if not HAS_MPL or self.canvas is None:
            return
        self.ax1.cla()
        self.ax2.cla()
        self._style_ax(self.ax1, "Plaintext")
        self._style_ax(self.ax2, "Ciphertext")
        self.canvas.draw()

    # ── helpers ───────────────────────────────────────────────────────────────

    @staticmethod
    def _style_ax(ax, title: str):
        """Apply consistent dark-theme styling to a Matplotlib Axes."""
        ax.set_facecolor(BG3)
        ax.tick_params(colors=FG2, labelsize=7)
        ax.set_title(title, color=FG2, fontsize=9)
        ax.set_xlabel("Byte value", color=FG2, fontsize=7)
        ax.set_ylabel("Count",      color=FG2, fontsize=7)
        for spine in ax.spines.values():
            spine.set_edgecolor("#30363d")
