"""Independent analytical kets and expected outcomes for all 214 thesis cases."""

from itertools import product
from math import ceil, log2

import numpy as np
import pytest

from superdense_coding import circuits as q
from superdense_coding import foundations as f
from superdense_coding import protocols as p
from superdense_coding.analysis import resources, success

qubits = [w for n in range(2, 7) for w in p.messages(n)]
pairs = [(d, m, n) for d in range(2, 7) for m, n in product(range(d), repeat=2)]
assert len(qubits) == 124 and len(pairs) == 90


def close(a, b):
    np.testing.assert_allclose(a, b, rtol=0, atol=1e-10)


@pytest.mark.parametrize("word", qubits)
def test_binary(word):
    N = len(word)
    shifts, n = (word[1:], word[0]) if N == 2 else (word[:-1], word[-1])
    i = int(shifts + "0", 2)
    ket = (f.basis(2**N, i) + (-1) ** int(n) * f.basis(2**N, 2**N - 1 - i)) / np.sqrt(2)
    close(p.encode(word), ket)
    close(q.state(word, "encoded"), ket)
    close(q.state(word, "prepared"), f.ghz(N))
    out = n + "".join(str(int(x) ^ int(shifts[0])) for x in shifts[1:]) + shifts[0]
    target = f.basis(2**N, int(out, 2))
    assert f.equivalent(p.decode(ket), target)
    close(q.state(word), p.decode(ket))
    close(f.born(q.state(word)), target.real)
    assert p.recover(out) == word and success(word, {out[::-1]: 1}) == 1


@pytest.mark.parametrize("d,m,n", pairs)
def test_qudit(d, m, n):
    v = np.zeros((d, d), complex)
    for j in range(d):
        v[(j + m) % d, j] = np.exp(2j * np.pi * j * n / d) / np.sqrt(d)
    ket = p.bell(d, m, n)
    close(v.ravel(), ket)
    close(f.dagger(p.weyl(d, m, n)) @ p.weyl(d, m, n), np.eye(d))
    decoded = p.unbell(ket, d)
    close(decoded, f.basis(d * d, m * d + n))
    close(f.born(decoded).sum(), 1)
    close(v @ f.dagger(v), np.eye(d) / d)


@pytest.mark.parametrize("d", range(2, 8))
def test_structure(d):
    x, z, F, S = f.shift(d), f.phase(d), f.fourier(d), f.add(d)
    for u in (x, z, F, S):
        close(f.dagger(u) @ u, np.eye(len(u)))
    close(z @ x, np.exp(2j * np.pi / d) * x @ z)
    for u in (x, z):
        close(np.linalg.matrix_power(u, d), np.eye(d))
    for j in range(d):
        close(x @ f.basis(d, j), f.basis(d, (j + 1) % d))
        close(z @ f.basis(d, j), np.exp(2j * np.pi * j / d) * f.basis(d, j))
        for k in range(d):
            close(S @ f.basis(d * d, d * j + k), f.basis(d * d, d * j + (j + k) % d))
    close(
        f.gram([p.bell(d, i, j) for i, j in product(range(d), repeat=2)]), np.eye(d * d)
    )
    states = [p.encode(w) for w in p.messages(d)]
    close(f.gram(states), np.eye(2**d))
    r = resources("qudit", d)
    assert r["bits"] == pytest.approx(2 * log2(d))
    assert r["qubits_per_local_register"] == ceil(log2(d))
    s = resources("standard" if d == 2 else "GHZ", d)
    assert s["bits"] == d and s["bits_per_carrier"] == d / (d - 1)


def test_base():
    for g in [f.X, f.Y, f.Z, f.H, f.CNOT]:
        close(f.dagger(g) @ g, np.eye(len(g)))
    close(f.tensor(f.basis(2, 1), f.basis(2, 0)), f.basis(4, 2))
    close(f.normalize([1, 1j]), [1 / np.sqrt(2), 1j / np.sqrt(2)])
    assert f.equivalent(1j * f.ghz(2), f.ghz(2))
    assert not f.equivalent(p.encode("00"), p.encode("10"))
    close(q.state("101", "encoded", figure_order=True), -p.encode("101"))
    close(f.gram([[1, 0], [1j, 0]]), [[1, 1j], [-1j, 1]])


def test_aer():
    for size in (2, 3, 4):
        for w, c in q.sample(size, 64).items():
            assert sum(c.values()) == 64 and success(w, c) == 1


@pytest.mark.parametrize(
    "call",
    [
        lambda: f.normalize([0]),
        lambda: f.born([1, 1]),
        lambda: f.basis(2, 2),
        lambda: p.encode("11a"),
        lambda: p.messages(True),
        lambda: p.weyl(2, 0, -1),
        lambda: f.shift(1),
        lambda: resources("standard", 3),
        lambda: q.circuit("01", "other"),
        lambda: success("00", {}),
        lambda: success("00", {"00": -1}),
    ],
)
def test_bad_input(call):
    with pytest.raises(ValueError):
        call()
