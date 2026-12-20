"""Only synthetic local fixtures. There are no historical hardware counts here."""

import json
from pathlib import Path

import numpy as np
import pytest

from superdense_coding.analysis import aggregate
from superdense_coding.circuits import complexity
from superdense_coding.hardware import plan, prepare, report, submit, unpack


def test_local_runtime():
    from qiskit.providers.fake_provider import GenericBackendV2
    from qiskit_ibm_runtime import SamplerV2

    backend = GenericBackendV2(num_qubits=3, seed=12, noise_info=False)
    batch = plan([3], 1, 32)[0]
    circuits = prepare(backend, batch)
    result = SamplerV2(mode=backend).run(circuits, shots=batch["shots"]).result()
    record = unpack(result, batch)
    assert set(record["counts"]) == set(batch["labels"])


def test_opt_in(tmp_path):
    batches = plan()
    assert sum(len(b["labels"]) * b["shots"] for b in batches) == 86016
    with pytest.raises(PermissionError):
        submit(tmp_path, "unused", batches)
    with pytest.raises(ValueError):
        plan([2, 2])


def test_fixture(tmp_path):
    records = []
    for run, hits in enumerate([8, 10], 1):
        counts = {
            w: {w[::-1]: hits, format(3 - int(w[::-1], 2), "02b"): 10 - hits}
            for w in ["00", "01", "10", "11"]
        }
        r = dict(N=2, run=run, backend="synthetic", level=1, shots=10, counts=counts)
        records.append(r)
        (tmp_path / f"N2-run{run}.json").write_text(json.dumps(r))
    m, p = aggregate(records)
    np.testing.assert_allclose(m["mean"], 0.9)
    np.testing.assert_allclose(p["std"], np.sqrt(0.02))
    report(tmp_path)
    assert (tmp_path / "comparison.png").is_file()
    with pytest.raises(ValueError):
        aggregate(records * 2)
    records[0]["counts"].pop("00")
    with pytest.raises(ValueError):
        aggregate(records)


def test_depth():
    table = complexity([1])
    for n in range(2, 5):
        original = [r for r in table if r["N"] == n and r["setting"] == "logical"]
        assert len(original) == 2**n
        assert all(r["two"] == 2 * (n - 1) for r in original)
        assert all(r["gates"] == r["single"] + r["two"] for r in original)
        assert (
            min(r["depth"] for r in original),
            max(r["depth"] for r in original),
        ) == (2 * n + 1, 2 * n + 3)
        assert (
            next(r for r in table if r["message"] == "0" * n and r["setting"] == "L1")[
                "gates"
            ]
            == 0
        )


def test_saved():
    files = list(
        (Path(__file__).resolve().parents[1] / "results/simulated").glob("*.npz")
    )
    assert len(files) == 10
    for f in files:
        with np.load(f) as a:
            v = a["encoded"]
            np.testing.assert_allclose(a["gram"], v.conj() @ v.T, atol=1e-10)
            np.testing.assert_allclose(a["squared"], np.eye(len(v)), atol=1e-10)
            np.testing.assert_allclose(a["probabilities"].sum(1), 1)
