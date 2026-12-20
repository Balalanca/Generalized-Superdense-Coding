"""Opt-in Runtime pipeline. Import and offline planning never open an IBM account."""

import argparse
import json
import os
from datetime import datetime, timezone
from importlib.metadata import version
from pathlib import Path

from qiskit import transpile

from .analysis import aggregate
from .circuits import SEED, circuit, metrics
from .foundations import integer
from .protocols import messages


def plan(
    sizes=(2, 3, 4), repetitions: int = 3, shots: int = 1024, level: int = 1
) -> list[dict]:
    """One batch per protocol per repetition, one circuit per message."""
    if not sizes or len(set(sizes)) != len(sizes) or integer(level) > 3:
        raise ValueError("Choose distinct sizes and a level from zero to three")
    if any(n not in (2, 3, 4) for n in sizes):
        raise ValueError("Hardware scope is N=2,3,4")
    return [
        dict(N=n, run=r, shots=integer(shots, 1), level=level, labels=messages(n))
        for r in range(1, integer(repetitions, 1) + 1)
        for n in sizes
    ]


def connect():
    """Use an environment token or an existing IBM Quantum Platform account."""
    from qiskit_ibm_runtime import QiskitRuntimeService

    options = {"channel": "ibm_quantum_platform"}
    for key in ("token", "instance"):
        if value := os.getenv("QISKIT_IBM_" + key.upper()):
            options[key] = value
    return QiskitRuntimeService(**options)


def prepare(backend, batch: dict) -> list:
    """Compile the measured circuits for the selected target, in label order."""
    circuits = [circuit(w, "measured") for w in batch["labels"]]
    return transpile(
        circuits,
        backend=backend,
        optimization_level=batch["level"],
        seed_transpiler=SEED,
        num_processes=1,
    )


def unpack(result, batch: dict) -> dict:
    """Read the named register for every Sampler PUB and check total shots."""
    counts = {
        w: dict(pub.data.meas.get_counts())
        for w, pub in zip(batch["labels"], result, strict=True)
    }
    record = {**batch, "counts": counts}
    aggregate([record])
    return record


def write(path: Path, data) -> None:
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(data, indent=2) + "\n", encoding="utf8")
    tmp.replace(path)


def submit(
    folder: Path, backend_name: str, batches: list, *, approved: bool = False
) -> None:
    """The only submission path. Each job ID is saved before waiting for its result."""
    if approved is not True:
        raise PermissionError("Explicit hardware approval required")
    if not backend_name:
        raise ValueError("Specify a backend from discovery")
    from qiskit_ibm_runtime import SamplerV2

    service = connect()
    backend = service.backend(backend_name)
    if (
        backend.configuration().simulator
        or not backend.status().operational
        or backend.num_qubits < max(b["N"] for b in batches)
    ):
        raise ValueError(
            "Backend must be operational physical hardware with enough qubits"
        )
    folder.mkdir(exist_ok=False, parents=True)
    sampler = SamplerV2(mode=backend)
    write(folder / "plan.json", batches)
    compiled = {}
    for b in batches:
        key = (b["N"], b["level"])
        if key not in compiled:
            compiled[key] = prepare(backend, b)
        circuits = compiled[key]
        meta = {
            **b,
            "backend": backend.name,
            "seed_transpiler": SEED,
            "software": {
                name: version(name) for name in ["qiskit", "qiskit-ibm-runtime"]
            },
            "circuits": [
                dict(**metrics(c), layout=c.layout.final_index_layout())
                for c in circuits
            ],
            "requested_utc": datetime.now(timezone.utc).isoformat(),
        }
        job = sampler.run(circuits, shots=b["shots"])
        meta["job_id"] = job.job_id()
        path = folder / f"N{b['N']}-run{b['run']}.json"
        write(path, meta)
        write(path, unpack(job.result(), meta))


def retrieve(folder: Path) -> None:
    """Fetch pending results by saved ID. Never submit replacements."""
    service = connect()
    for path in folder.glob("N*-run*.json"):
        meta = json.loads(path.read_text(encoding="utf8"))
        if "counts" not in meta:
            write(path, unpack(service.job(meta["job_id"]).result(), meta))


def report(folder: Path) -> None:
    """Reanalyse complete batches. Results stay with their source records."""
    import matplotlib.pyplot as plt

    from .visualization import rates

    records = [
        json.loads(p.read_text(encoding="utf8"))
        for p in sorted(folder.glob("N*-run*.json"))
    ]
    if any("counts" not in r for r in records):
        raise ValueError("Retrieve pending jobs first")
    if (folder / "plan.json").exists():
        expected = json.loads((folder / "plan.json").read_text(encoding="utf8"))
        if sorted((r["N"], r["run"]) for r in records) != sorted(
            (r["N"], r["run"]) for r in expected
        ):
            raise ValueError("Incomplete campaign. Inspect plan.json and saved jobs.")
    if len({(r["backend"], r["level"], r["shots"]) for r in records}) != 1:
        raise ValueError("Analyse one backend, shot budget and level at a time")
    msg, protocol = aggregate(records)
    msg.to_csv(folder / "by_message.csv", index=False)
    protocol.to_csv(folder / "by_protocol.csv", index=False)
    for n, group in msg.groupby("N"):
        fig = rates(
            group.message,
            group["mean"],
            group["std"].fillna(0),
            f"{records[0]['backend']} / N = {n}",
        )
        fig.savefig(folder / f"N{n}.png", dpi=200)
        plt.close(fig)
    fig = rates(
        [f"N = {n}" for n in protocol.N],
        protocol["mean"],
        protocol["std"].fillna(0),
        records[0]["backend"],
    )
    fig.savefig(folder / "comparison.png", dpi=200)
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "action",
        choices=["plan", "list", "submit", "retrieve", "report"],
        nargs="?",
        default="plan",
    )
    parser.add_argument("--backend")
    parser.add_argument(
        "--folder", type=Path, default=Path("results/hardware/campaign")
    )
    parser.add_argument("--sizes", nargs="+", type=int, default=[2, 3, 4])
    parser.add_argument("--repetitions", type=int, default=3)
    parser.add_argument("--shots", type=int, default=1024)
    parser.add_argument("--level", type=int, default=1)
    parser.add_argument("--approve-hardware", action="store_true")
    a = parser.parse_args()
    batches = plan(a.sizes, a.repetitions, a.shots, a.level)
    if a.action == "plan":
        print(
            len(batches),
            "jobs,",
            sum(len(b["labels"]) * b["shots"] for b in batches),
            "shots",
        )
    elif a.action == "list":
        for backend in connect().backends(
            simulator=False, operational=True, min_num_qubits=max(a.sizes)
        ):
            print(backend.name, backend.num_qubits)
    elif a.action == "submit":
        submit(a.folder, a.backend, batches, approved=a.approve_hardware)
        report(a.folder)
    elif a.action == "retrieve":
        retrieve(a.folder)
    else:
        report(a.folder)


if __name__ == "__main__":
    main()
