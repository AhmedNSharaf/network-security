"""
RC4 Cipher Visualizer – Entry Point
====================================
Run this file to start the application:

    python project.py

Module layout
-------------
project.py          ← you are here (entry point only)
constants.py        ← colour palette & fonts
rc4_engine.py       ← pure RC4 logic (KSA, PRGA, crypt)
app_state.py        ← shared mutable state (AppState)
widgets.py          ← styled widget factories
ksa_panel.py        ← KSAPanel  (S-array step visualiser)
prga_panel.py       ← PRGAPanel (XOR table visualiser)
output_panel.py     ← OutputPanel (text / hex / binary output)
histogram_panel.py  ← HistogramPanel (matplotlib byte-freq charts)
comparison_panel.py ← ComparisonPanel (RC4 vs AES table)
main_window.py      ← MainWindow (root window + controller)
"""

from main_window import MainWindow

if __name__ == "__main__":
    app = MainWindow()
    app.run()