"""Chapter 2. Tensor factors in written order, with the first index most significant."""

from functools import reduce
from numbers import Integral

import numpy as np


def integer(value: int, minimum: int = 0) -> int:
    if isinstance(value, bool) or not isinstance(value, Integral) or value < minimum:
        raise ValueError(f"Expected an integer >= {minimum}")
    return int(value)


def basis(d: int, j: int) -> np.ndarray:
    d, j = integer(d, 2), integer(j)
    if j >= d:
        raise ValueError("Basis index outside dimension")
    v = np.zeros(d, complex)
    v[j] = 1
    return v


def tensor(*factors: np.ndarray) -> np.ndarray:
    """Kronecker product in left-to-right thesis order."""
    return reduce(np.kron, factors)


def dagger(a: np.ndarray) -> np.ndarray:
    return np.asarray(a).conj().T


def inner(x: np.ndarray, y: np.ndarray) -> complex:
    if np.ndim(x) != 1 or np.shape(x) != np.shape(y):
        raise ValueError("Expected equal-length vectors")
    return np.vdot(x, y)


def normalize(v: np.ndarray) -> np.ndarray:
    norm = np.linalg.norm(v)
    if not norm or not np.isfinite(norm) or np.ndim(v) != 1:
        raise ValueError("Expected a finite nonzero vector")
    return np.asarray(v, complex) / norm


def born(v: np.ndarray) -> np.ndarray:
    p = np.abs(v) ** 2
    if p.ndim != 1 or not np.isclose(p.sum(), 1, rtol=0, atol=1e-10):
        raise ValueError("Expected a normalized state")
    return p


def equivalent(a: np.ndarray, b: np.ndarray) -> bool:
    """Compare normalized pure states modulo one common phase."""
    born(a)
    born(b)
    return bool(np.allclose(a, inner(b, a) * b, atol=1e-10, rtol=0))


def gram(states: np.ndarray) -> np.ndarray:
    """Row i stores ket i. Entry ij is <i|j>."""
    a = np.asarray(states, complex)
    if a.ndim != 2:
        raise ValueError("Stack state vectors as rows")
    return a.conj() @ a.T


def shift(d: int) -> np.ndarray:
    return np.roll(np.eye(integer(d, 2), dtype=complex), 1, axis=0)


def phase(d: int) -> np.ndarray:
    return np.diag(np.exp(2j * np.pi * np.arange(integer(d, 2)) / d))


def fourier(d: int) -> np.ndarray:
    j = np.arange(integer(d, 2))
    return np.exp(2j * np.pi * np.outer(j, j) / d) / np.sqrt(d)


def add(d: int) -> np.ndarray:
    """Dense SUM gate |a,b> -> |a,b+a mod d>. O(d^4) entries."""
    d = integer(d, 2)
    a, b = np.divmod(np.arange(d * d), d)
    return np.eye(d * d, dtype=complex)[:, a * d + (b + a) % d]


def ghz(size: int, d: int = 2) -> np.ndarray:
    """Equal superposition of constant digit strings, including Bell for size two."""
    size, d = integer(size, 2), integer(d, 2)
    state = np.zeros(d**size, complex)
    state[:: (d**size - 1) // (d - 1)] = 1 / np.sqrt(d)
    return state


I = np.eye(2, dtype=complex)
X = shift(2)
Y = np.array([[0, -1j], [1j, 0]])
Z = np.diag([1, -1]).astype(complex)
H = np.array([[1, 1], [1, -1]]) / np.sqrt(2)
CNOT = add(2)
