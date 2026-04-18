"""
ksa_panel.py
============
KSAPanel – visualises the RC4 Key Scheduling Algorithm step by step.

Features
--------
* 16 × 16 scrollable grid of all 256 S-array cells.
* Highlights the two cells being swapped at each step (red).
* Shows the repeated-key T-array values.
* Displays current i and j values with a textual explanation.
* "Next Step" button for manual stepping.
* "Run Auto" button for automatic playback (runs in a daemon thread).
"""

import tkinter as tk
from tkinter import ttk
import time
import threading

from app_state import AppState
from rc4_engine import RC4Engine
from constants import (
    BG2, BG3, ACCENT, ACCENT3, ACCENT4,
    FG2, MONO, MONO_SM, HEADING,
)
from widgets import make_frame, make_label, make_button


class KSAPanel:
    """
    Visualises the Key Scheduling Algorithm step by step.

    Call ``load()`` after a new encryption so the panel pre-computes all
    256 KSA steps and resets its position to step 0.
    """

    COLS = 16   # columns in the S-array grid (16 × 16 = 256 cells)

    def __init__(self, parent: tk.Widget, state: AppState):
        self.state       = state
        self.auto_running = False
        self._prev_swap  = None

        # ── outer frame ──────────────────────────────────────────────────────
        self.frame = make_frame(parent)
        self.frame.pack(fill="both", expand=True, padx=6, pady=6)

        # section title bar
        hdr = tk.Frame(self.frame, bg=BG3)
        hdr.pack(fill="x", pady=(0, 4))
        tk.Label(hdr, text="KSA  ·  Key Scheduling Algorithm",
                 bg=BG3, fg=ACCENT, font=HEADING).pack(side="left", padx=6)

        # ── i / j info row ───────────────────────────────────────────────────
        info = tk.Frame(self.frame, bg=BG2)
        info.pack(fill="x", pady=2)
        self.lbl_i   = make_label(info, "i = —",           fg=ACCENT4, font=MONO)
        self.lbl_j   = make_label(info, "j = —",           fg=ACCENT3, font=MONO)
        self.lbl_exp = make_label(info, "Run encryption first.", fg=FG2,  font=MONO_SM)
        for w in (self.lbl_i, self.lbl_j, self.lbl_exp):
            w.pack(side="left", padx=8)

        # ── S-array scrollable grid ──────────────────────────────────────────
        grid_frame = tk.Frame(self.frame, bg=BG2)
        grid_frame.pack(fill="both", expand=True, pady=4)

        canvas = tk.Canvas(grid_frame, bg=BG3, highlightthickness=0, height=220)
        vsb    = ttk.Scrollbar(grid_frame, orient="vertical", command=canvas.yview)
        canvas.configure(yscrollcommand=vsb.set)
        vsb.pack(side="right", fill="y")
        canvas.pack(side="left", fill="both", expand=True)

        self._s_inner = tk.Frame(canvas, bg=BG3)
        canvas.create_window((0, 0), window=self._s_inner, anchor="nw")
        self._s_inner.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all")),
        )

        self._cells: list[tuple[tk.Frame, tk.Label]] = []
        self._build_grid()

        # ── T-array display ──────────────────────────────────────────────────
        t_frame = tk.Frame(self.frame, bg=BG2)
        t_frame.pack(fill="x", pady=2)
        make_label(t_frame, "T array (key bytes):", fg=FG2).pack(side="left", padx=6)
        self._t_text = tk.Text(t_frame, height=2, bg=BG3, fg="#3fb950",
                               font=MONO_SM, relief="flat", state="disabled")
        self._t_text.pack(side="left", fill="x", expand=True, padx=4)

        # ── step controls ────────────────────────────────────────────────────
        ctrl = tk.Frame(self.frame, bg=BG2)
        ctrl.pack(fill="x", pady=4)
        self.btn_step = make_button(ctrl, "▶ Next Step", self._step,  color="#388bfd")
        self.btn_auto = make_button(ctrl, "⏩ Run Auto",  self._toggle_auto, color="#1f6feb")
        self.lbl_prog = make_label(ctrl, "Step 0 / 256", fg=FG2, font=MONO_SM)
        self.btn_step.pack(side="left", padx=4)
        self.btn_auto.pack(side="left", padx=4)
        self.lbl_prog.pack(side="left", padx=10)

    # ── grid construction ─────────────────────────────────────────────────────

    def _build_grid(self):
        """Create 256 labelled cells in a 16 × 16 grid."""
        CELL = 30
        for idx in range(256):
            r, c = divmod(idx, self.COLS)
            f = tk.Frame(self._s_inner, bg=BG3,
                         width=CELL, height=CELL,
                         highlightbackground="#30363d",
                         highlightthickness=1)
            f.grid(row=r, column=c, padx=1, pady=1)
            f.grid_propagate(False)
            lbl = tk.Label(f, text=str(idx), bg=BG3, fg=FG2, font=MONO_SM)
            lbl.place(relx=.5, rely=.5, anchor="center")
            self._cells.append((f, lbl))

    # ── public API ────────────────────────────────────────────────────────────

    def load(self):
        """
        Pre-compute all KSA steps from the current state key and reset
        the visualiser to step 0.  Call this after every new encryption.
        """
        self._steps = list(RC4Engine.ksa_steps(self.state.key))
        self.state.ksa_steps = self._steps
        self.state.ksa_index = 0
        self._prev_swap = None
        self._update_t_array()
        self._render_step(0)

    def reset_display(self):
        """Restore the panel to its blank / pre-encryption state."""
        self.auto_running = False
        self.state.ksa_index = 0
        for idx in range(256):
            f, lbl = self._cells[idx]
            f.configure(bg=BG3)
            lbl.configure(bg=BG3, fg=FG2, text=str(idx))
        self.lbl_i.configure(text="i = —")
        self.lbl_j.configure(text="j = —")
        self.lbl_exp.configure(text="Run encryption first.")
        self.lbl_prog.configure(text="Step 0 / 256")
        self._clear_t()

    # ── stepping logic ────────────────────────────────────────────────────────

    def _step(self):
        """Advance the visualiser by one KSA step."""
        idx = self.state.ksa_index
        if not self.state.ksa_steps or idx >= len(self.state.ksa_steps):
            return
        self._render_step(idx)
        self.state.ksa_index += 1

    def _render_step(self, idx: int):
        """Render the state of S after step *idx*."""
        steps = self.state.ksa_steps
        if not steps:
            return

        i, j, S, (si, sj) = steps[idx]

        # Clear previous swap highlights
        if self._prev_swap:
            for p in self._prev_swap:
                f, lbl = self._cells[p]
                f.configure(bg=BG3)
                lbl.configure(bg=BG3, fg=FG2)

        # Update all cell values
        for n in range(256):
            _, lbl = self._cells[n]
            lbl.configure(text=str(S[n]))

        # Highlight the two swapped cells in red
        for p in (si, sj):
            f, lbl = self._cells[p]
            f.configure(bg=ACCENT3)
            lbl.configure(bg=ACCENT3, fg="#000000")
        self._prev_swap = (si, sj)

        key_len = len(self.state.key)
        self.lbl_i.configure(text=f"i = {i}")
        self.lbl_j.configure(text=f"j = {j}")
        self.lbl_exp.configure(
            text=(
                f"Swap S[{si}]={S[sj]} ↔ S[{sj}]={S[si]}   "
                f"key[{i}%{key_len}]={self.state.key[i % key_len]}"
            )
        )
        self.lbl_prog.configure(text=f"Step {idx + 1} / 256")

    def _toggle_auto(self):
        """Start or stop automatic playback."""
        if self.auto_running:
            self.auto_running = False
            self.btn_auto.configure(text="⏩ Run Auto")
        else:
            self.auto_running = True
            self.btn_auto.configure(text="⏹ Stop")
            threading.Thread(target=self._auto_run, daemon=True).start()

    def _auto_run(self):
        """Background thread: advance one step every 40 ms."""
        while self.auto_running and self.state.ksa_index < len(self.state.ksa_steps):
            self.frame.after(0, self._step)
            time.sleep(0.04)
        self.auto_running = False
        self.frame.after(0, lambda: self.btn_auto.configure(text="⏩ Run Auto"))

    # ── T-array display ───────────────────────────────────────────────────────

    def _update_t_array(self):
        """Populate the T-array text widget with repeated key bytes."""
        key = self.state.key
        T   = [key[i % len(key)] for i in range(256)]
        text = " ".join(f"{v:3d}" for v in T)
        self._t_text.configure(state="normal")
        self._t_text.delete("1.0", "end")
        self._t_text.insert("end", text)
        self._t_text.configure(state="disabled")

    def _clear_t(self):
        """Empty the T-array text widget."""
        self._t_text.configure(state="normal")
        self._t_text.delete("1.0", "end")
        self._t_text.configure(state="disabled")
