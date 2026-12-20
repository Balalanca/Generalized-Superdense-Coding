"""Resource counts and repeated-measurement analysis. No historical inputs."""

from collections.abc import Mapping
from math import log2

import pandas as pd

from .foundations import integer
from .protocols import messages, recover


def resources(family: str, size: int) -> dict:
    """Size is d for a pair of qudits or N for a qubit register."""
    k = integer(size, 2)
    if family == "qudit":
        M = k * k
        sent = 1
        register = (k - 1).bit_length()
        total = 2 * register
        ebits = log2(k)
    elif (family == "standard" and k == 2) or (family == "GHZ" and k >= 3):
        M = 2**k
        sent = k - 1
        register = 1
        total = k
        ebits = 1
    else:
        raise ValueError("Incompatible family and size")
    return dict(
        family=family,
        size=k,
        dimension=M,
        messages=M,
        bits=log2(M),
        fixed_bits=M.bit_length() - 1,
        transmitted=sent,
        bits_per_carrier=log2(M) / sent,
        qubits_per_local_register=register,
        total_register_qubits=total,
        receiver_cut_ebits=ebits,
    )


def scaling() -> pd.DataFrame:
    return pd.DataFrame(
        [resources("standard", 2)]
        + [resources("qudit", d) for d in range(2, 7)]
        + [resources("GHZ", n) for n in range(3, 7)]
    )


def success(word: str, counts: Mapping[str, int]) -> float:
    """Qiskit prints c[N-1] first. Reverse once before applying XOR recovery."""
    recover(word)
    total = correct = 0
    for key, count in counts.items():
        if not isinstance(key, str) or len(key) != len(word):
            raise ValueError("Wrong register width")
        total += integer(count)
        if recover(key[::-1]) == word:
            correct += count
    if not total:
        raise ValueError("No shots")
    return correct / total


def aggregate(records: list[dict]) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Average over messages within each run first. Sample SD across independent runs."""
    rows = []
    for r in records:
        n = integer(r["N"], 2)
        if set(r["counts"]) != set(messages(n)):
            raise ValueError("Incomplete message set")
        for w, c in r["counts"].items():
            if sum(c.values()) != integer(r["shots"], 1):
                raise ValueError("Incorrect shot total")
            rows.append(
                dict(N=n, run=integer(r["run"], 1), message=w, success=success(w, c))
            )
    if not rows:
        raise ValueError("No experiments")
    frame = pd.DataFrame(rows)
    if frame.duplicated(["N", "run", "message"]).any():
        raise ValueError("Duplicate run")

    def summary(data, keys):
        return data.groupby(keys).success.agg(["mean", "std", "count"]).reset_index()

    return summary(frame, ["N", "message"]), summary(
        frame.groupby(["N", "run"], as_index=False).success.mean(), ["N"]
    )
