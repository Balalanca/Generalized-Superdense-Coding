"""Qiskit implementations. Wire zero is the first factor in the thesis."""

import numpy as np
from qiskit import QuantumCircuit, transpile
from qiskit.circuit import Gate
from qiskit.quantum_info import Statevector
from qiskit_aer import AerSimulator

from .foundations import integer
from .protocols import messages, parameters

SEED = 2026


def circuit(
    word: str,
    stage: str = "decoded",
    *,
    figure_order: bool = False,
    schematic: bool = False,
) -> QuantumCircuit:
    """Build the circuit up to a stage. Symbolic gates are for drawings only."""
    shifts, n = parameters(word)
    if stage not in ("prepared", "encoded", "decoded", "measured"):
        raise ValueError("Unknown stage")
    size = len(word)
    qc = QuantumCircuit(size)
    qc.h(0)
    for j in range(1, size):
        qc.cx(0, j)
    if stage == "prepared":
        return qc
    if schematic:
        if size != 3:
            raise ValueError("Schematic is for three qubits")
        qc.barrier()
        for i, label in enumerate(["X^m1 Z^n", "X^m2"]):
            qc.append(Gate(label, 1, []), [i])
        qc.barrier()
    else:
        if n and not figure_order:
            qc.z(0)
        for i, m in enumerate(shifts):
            if m == "1":
                qc.x(i)
        if n and figure_order:
            qc.z(0)
    if stage == "encoded":
        return qc
    for j in reversed(range(1, size)):
        qc.cx(0, j)
    qc.h(0)
    if stage == "measured":
        qc.measure_all()
    return qc


def state(word: str, stage: str = "decoded", **options) -> np.ndarray:
    """Reverse tensor axes once to compare with thesis kets."""
    qc = circuit(word, stage, **options)
    return Statevector.from_instruction(qc).data.reshape((2,) * len(word)).T.ravel()


def sample(size: int, shots: int = 1024, seed: int = SEED) -> dict[str, dict]:
    """Ideal Aer shots. Keys remain in raw Qiskit register order."""
    labels = messages(size)
    backend = AerSimulator(max_parallel_threads=1)
    runs = [circuit(w, "measured") for w in labels]
    result = backend.run(
        runs, shots=integer(shots, 1), seed_simulator=integer(seed)
    ).result()
    return {w: dict(result.get_counts(i)) for i, w in enumerate(labels)}


def metrics(qc: QuantumCircuit) -> dict:
    """Depth includes measurement. Gate totals exclude measurement and barriers."""
    gates = [
        len(op.qubits)
        for op in qc.data
        if op.operation.name not in ("barrier", "measure")
    ]
    return dict(
        depth=qc.depth(), gates=len(gates), single=gates.count(1), two=gates.count(2)
    )


def complexity(levels=(0, 1, 2, 3)) -> list[dict]:
    """Fixed all-to-all basis, with each optimization level evaluated independently."""
    rows = []
    for size in (2, 3, 4):
        for word in messages(size):
            qc = circuit(word, "measured")
            rows.append(dict(N=size, message=word, setting="logical", **metrics(qc)))
            for level in levels:
                compiled = transpile(
                    qc,
                    basis_gates=["rz", "sx", "x", "cx"],
                    optimization_level=level,
                    seed_transpiler=SEED,
                )
                rows.append(
                    dict(N=size, message=word, setting=f"L{level}", **metrics(compiled))
                )
    return rows
