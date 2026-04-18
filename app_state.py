"""
app_state.py
============
Shared, mutable state container passed between all GUI panels.
Using a single object avoids global variables and makes dependencies explicit.
"""


class AppState:
    """
    Holds the results of the last encryption / decryption operation so that
    every panel can read them without tight coupling.

    Attributes
    ----------
    plaintext   : bytes   Original plaintext bytes.
    key         : bytes   Key bytes used for the operation.
    ciphertext  : bytes   Resulting ciphertext bytes.
    elapsed_ms  : float   Time the crypt() call took (milliseconds).
    ksa_steps   : list    Pre-computed list of KSA step tuples.
    prga_steps  : list    Pre-computed list of PRGA step tuples.
    ksa_index   : int     Current step index for the KSA visualiser.
    prga_index  : int     Current step index for the PRGA visualiser.
    final_S     : list    S-array after KSA completes.
    """

    def __init__(self):
        self.reset()

    def reset(self):
        """Return all fields to their initial empty state."""
        self.plaintext  = b""
        self.key        = b""
        self.ciphertext = b""
        self.elapsed_ms = 0.0
        self.ksa_steps  = []
        self.prga_steps = []
        self.ksa_index  = 0
        self.prga_index = 0
        self.final_S    = []
