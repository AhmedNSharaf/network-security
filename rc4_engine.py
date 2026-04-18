"""
rc4_engine.py
=============
Pure RC4 cipher implementation.  No GUI dependencies.

Classes
-------
RC4Engine
    ksa(key)           → 256-byte S-array after Key Scheduling
    ksa_steps(key)     → generator yielding one KSA step at a time
    prga_steps(S, n)   → generator yielding one PRGA step at a time
    crypt(data, key)   → encrypt or decrypt (XOR is symmetric)
"""


class RC4Engine:
    """
    Implements the RC4 stream cipher.

    KSA  – Key Scheduling Algorithm  (initialises the S-box from the key)
    PRGA – Pseudo-Random Generation  (produces a keystream to XOR with data)
    """

    # ── KSA ──────────────────────────────────────────────────────────────────

    @staticmethod
    def ksa(key: bytes) -> list:
        """
        Run the full Key Scheduling Algorithm and return the final S-array.

        Parameters
        ----------
        key : bytes
            The cipher key (1–256 bytes).

        Returns
        -------
        list[int]
            256-element permutation of 0–255.
        """
        S = list(range(256))
        j = 0
        for i in range(256):
            j = (j + S[i] + key[i % len(key)]) % 256
            S[i], S[j] = S[j], S[i]   # swap
        return S

    @staticmethod
    def ksa_steps(key: bytes):
        """
        Generator version of KSA – yields one step per iteration.

        Yields
        ------
        tuple : (i, j, S_copy, swap_pair)
            i, j      – current indices
            S_copy    – snapshot of S after the swap
            swap_pair – (i, j) indices that were swapped
        """
        S = list(range(256))
        j = 0
        for i in range(256):
            j = (j + S[i] + key[i % len(key)]) % 256
            S[i], S[j] = S[j], S[i]
            yield i, j, list(S), (i, j)

    # ── PRGA ─────────────────────────────────────────────────────────────────

    @staticmethod
    def prga_steps(S: list, length: int):
        """
        Generator version of PRGA – yields one keystream byte per call.

        Parameters
        ----------
        S      : list[int]  Final S-array from KSA (a *copy* is used).
        length : int        Number of keystream bytes to generate.

        Yields
        ------
        tuple : (i, j, keystream_byte, S_copy)
        """
        S = list(S)   # work on a local copy so the caller's array is unchanged
        i = j = 0
        for _ in range(length):
            i = (i + 1) % 256
            j = (j + S[i]) % 256
            S[i], S[j] = S[j], S[i]          # swap
            k = S[(S[i] + S[j]) % 256]        # output byte
            yield i, j, k, list(S)

    # ── Encrypt / Decrypt ─────────────────────────────────────────────────────

    @staticmethod
    def crypt(data: bytes, key: bytes) -> bytes:
        """
        Encrypt or decrypt *data* with *key*.

        RC4 is a symmetric stream cipher – applying it twice with the same key
        returns the original data (XOR is its own inverse).

        Parameters
        ----------
        data : bytes   Plaintext (or ciphertext when decrypting).
        key  : bytes   Cipher key.

        Returns
        -------
        bytes   Ciphertext (or plaintext when decrypting).
        """
        S = RC4Engine.ksa(key)
        i = j = 0
        keystream = []
        for _ in range(len(data)):
            i = (i + 1) % 256
            j = (j + S[i]) % 256
            S[i], S[j] = S[j], S[i]
            keystream.append(S[(S[i] + S[j]) % 256])
        return bytes(b ^ k for b, k in zip(data, keystream))
