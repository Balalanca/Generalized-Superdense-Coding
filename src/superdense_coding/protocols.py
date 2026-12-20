"""Chapters 3–5. NumPy amplitudes and classical reconstruction."""

from itertools import product

import numpy as np

from .foundations import H, X, Z, dagger, fourier, ghz, integer, phase, shift


def messages(size: int) -> list[str]:
    return ["".join(bits) for bits in product("01", repeat=integer(size, 2))]


def parameters(word: str) -> tuple[str, int]:
    """Return shifts and phase, preserving the distinct Chapter 3 label order."""
    if not isinstance(word, str) or len(word) < 2 or set(word) - set("01"):
        raise ValueError("Expected at least two binary digits")
    if len(word) == 2:
        return word[1], int(word[0])
    return word[:-1], int(word[-1])


def recover(wires: str) -> str:
    """Invert the classical XOR map on q0,...,q(N-1), never on a raw counts key."""
    parameters(wires)
    if len(wires) == 2:
        return wires
    first = wires[-1]
    return first + "".join(str(int(first) ^ int(bit)) for bit in wires[1:-1]) + wires[0]


def local(v: np.ndarray, gate: np.ndarray, wire: int) -> np.ndarray:
    """Apply a local matrix without constructing a full 2^N by 2^N matrix."""
    n = len(v).bit_length() - 1
    if 2**n != len(v) or integer(wire) >= n:
        raise ValueError("Invalid qubit register")
    a = np.moveaxis(v.reshape((2,) * n), wire, 0)
    return np.moveaxis((gate @ a.reshape(2, -1)).reshape(a.shape), 0, wire).ravel()


def encode(word: str) -> np.ndarray:
    shifts, n = parameters(word)
    v = ghz(len(word))
    if n:
        v = local(v, Z, 0)
    for i, m in enumerate(shifts):
        if m == "1":
            v = local(v, X, i)
    return v


def decode(v: np.ndarray) -> np.ndarray:
    """Undo fan-out by complementing all targets in the control-one block."""
    if len(v) < 4 or np.ndim(v) != 1:
        raise ValueError("Expected a multi-qubit state")
    a = v.reshape(2, -1).copy()
    a[1] = a[1, ::-1].copy()
    return (H @ a).ravel()


def weyl(d: int, m: int, n: int) -> np.ndarray:
    d = integer(d, 2)
    if max(integer(m), integer(n)) >= d:
        raise ValueError("Shift and phase must be less than d")
    return np.linalg.matrix_power(shift(d), m) @ np.linalg.matrix_power(phase(d), n)


def bell(d: int, m: int, n: int) -> np.ndarray:
    """Left multiplication acts on Alice's index of the coefficient matrix."""
    return (weyl(d, m, n) @ ghz(2, d).reshape(d, d)).ravel()


def unbell(state: np.ndarray, d: int) -> np.ndarray:
    """Subtract Bob's index from Alice's and apply F dagger on Bob."""
    d = integer(d, 2)
    a = state.reshape(d, d)
    j = np.arange(d)
    shifted = a[(j[:, None] + j) % d, j]
    return (shifted @ dagger(fourier(d)).T).ravel()
