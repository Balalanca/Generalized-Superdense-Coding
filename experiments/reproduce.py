"""Regenerate tables and visualisations without accessing IBM Quantum."""

import argparse
import json
from itertools import product
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from superdense_coding import visualization as plots
from superdense_coding.analysis import scaling, success
from superdense_coding.circuits import complexity, sample, state
from superdense_coding.foundations import born, equivalent, gram
from superdense_coding.protocols import bell, decode, encode, messages, recover, unbell

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results" / "simulated"
FIG = ROOT / "figures"


def save(fig, name):
    for suffix in ("png", "pdf"):
        fig.savefig(
            FIG / f"{name}.{suffix}",
            dpi=220,
            bbox_inches="tight",
            metadata={"CreationDate": None, "ModDate": None} if suffix == "pdf" else {},
        )
    plt.close(fig)


def ideal():
    rows = []
    summary = []
    for family, k in (
        [("standard", 2)]
        + [("qudit", d) for d in range(2, 7)]
        + [("GHZ", n) for n in range(3, 7)]
    ):
        pair = family == "qudit"
        labels = list(product(range(k), repeat=2)) if pair else messages(k)
        vectors = []
        probabilities = []
        name = f"{family}_{k}"
        for label in labels:
            if pair:
                v = bell(k, *label)
                p = born(unbell(v, k))
                out = divmod(int(p.argmax()), k)
                outcome = out
            else:
                v = encode(label)
                if not equivalent(v, state(label, "encoded")) or not equivalent(
                    decode(v), state(label)
                ):
                    raise ArithmeticError(f"Circuit mismatch for {label}")
                p = born(state(label))
                outcome = format(int(p.argmax()), f"0{k}b")
                out = recover(outcome)
            if out != label or abs(p.max() - 1) > 1e-10:
                raise ArithmeticError(f"Decoding failure {name} {label}")
            rows.append(
                dict(
                    family=family,
                    size=k,
                    message=label,
                    wire_outcome=outcome,
                    decoded=out,
                    probability=p.max(),
                    result="PASS",
                )
            )
            vectors.append(v)
            probabilities.append(p)
        G = gram(vectors)
        residual = float(np.max(abs(G - np.eye(len(labels)))))
        if residual > 1e-10:
            raise ArithmeticError(f"Gram failure for {name}")
        summary.append(
            dict(
                family=family,
                size=k,
                messages=len(labels),
                max_gram_error=residual,
                min_success=min(map(max, probabilities)),
            )
        )
        np.savez_compressed(
            OUT / f"{name}.npz",
            labels=np.array(list(map(str, labels))),
            encoded=vectors,
            gram=G,
            squared=abs(G) ** 2,
            probabilities=probabilities,
        )
        save(
            plots.overlap(
                G, labels, f"{family.capitalize()}  /  {'d' if pair else 'N'} = {k}"
            ),
            name,
        )
    pd.DataFrame(rows).to_csv(OUT / "messages.csv", index=False)
    pd.DataFrame(summary).to_csv(OUT / "verification.csv", index=False)
    print(
        len(rows),
        "verified. Maximum Gram error",
        max(r["max_gram_error"] for r in summary),
    )
    counts = sample(2)
    if any(success(w, c) != 1 for w, c in counts.items()):
        raise ArithmeticError("Ideal sampling failed")
    (OUT / "aer.json").write_text(json.dumps(counts, indent=2) + "\n", encoding="utf8")
    save(plots.diagram("01"), "standard_circuit")
    save(plots.diagram("101"), "three_circuit")
    save(plots.diagram("101", True), "three_schematic")


def resources():
    table = scaling()
    table.to_csv(OUT / "resources.csv", index=False)
    save(plots.capacities(table), "capacity")


def compile_study():
    table = pd.DataFrame(complexity())
    table.to_csv(OUT / "complexity.csv", index=False)
    table.groupby(["N", "setting"]).depth.agg(["min", "max"]).to_csv(
        OUT / "depth_ranges.csv"
    )
    save(plots.depths(table), "depths")


def historical():
    save(
        plots.historical(pd.read_csv(ROOT / "results/historical/fez.csv")),
        "reported_fez",
    )


if __name__ == "__main__":
    tasks = {
        "ideal": ideal,
        "resources": resources,
        "complexity": compile_study,
        "historical": historical,
    }
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("task", choices=["all", *tasks], default="all", nargs="?")
    args = parser.parse_args()
    OUT.mkdir(exist_ok=True, parents=True)
    FIG.mkdir(exist_ok=True)
    for name, run in tasks.items():
        if args.task in ("all", name):
            print(name, flush=True)
            run()
