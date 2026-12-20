"""Plots use probability units internally. Return figures for notebooks and scripts."""

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.ticker import MaxNLocator, PercentFormatter

from .circuits import circuit

BLUE = "#16577b"
RED = "#b44b25"


def chart(title: str, ylabel: str):
    fig, ax = plt.subplots(figsize=(7.4, 3.8), layout="constrained")
    ax.set_title(title, loc="left", weight="bold", pad=14, color="#132c45")
    ax.set_ylabel(ylabel)
    ax.spines[["top", "right"]].set_visible(False)
    ax.set_axisbelow(True)
    ax.grid(axis="y", color="#e2e8ee")
    return fig, ax


def overlap(G, labels, title):
    fig, ax = plt.subplots(figsize=(5.4, 4.7), layout="constrained")
    im = ax.imshow(abs(G) ** 2, vmin=0, vmax=1, cmap="viridis", interpolation="nearest")
    ax.set(title=title, xlabel="Encoded state j", ylabel="Encoded state i")
    ticks = np.arange(len(labels))
    if len(labels) > 10:
        ticks = ticks[:: max(2, len(labels) // 7)]
        labels = [str(k) for k in ticks]
        ax.set(xlabel="Column index", ylabel="Row index")
    ax.set_xticks(ticks, labels, rotation=50, ha="right", fontsize=8)
    ax.set_yticks(ticks, labels, fontsize=8)
    fig.colorbar(im, ax=ax, label="Squared overlap", shrink=0.86)
    return fig


def diagram(word: str, schematic: bool = False):
    return circuit(word, "measured", figure_order=True, schematic=schematic).draw(
        "mpl", fold=-1
    )


def capacities(table):
    fig, axes = plt.subplots(1, 2, figsize=(10, 4), layout="constrained")
    for ax, is_pair in zip(axes, [True, False]):
        t = table[(table.family == "qudit") == is_pair]
        ax.plot(t["size"], t.bits, "o-", color=BLUE, label="Total bits")
        if not is_pair:
            ax.plot(
                t["size"],
                t.bits_per_carrier,
                "s--",
                color=RED,
                label="Bits per sent qubit",
            )
        else:
            ax.plot(
                t["size"], t.fixed_bits, "s--", color=RED, label="Fixed binary payload"
            )
        ax.set(
            xlabel="Local dimension d" if is_pair else "Qubits N",
            ylabel="Bits",
            xticks=t["size"],
            ylim=(0, 7),
        )
        ax.set_title(
            "One transmitted qudit" if is_pair else "N − 1 transmitted qubits",
            loc="left",
            weight="bold",
        )
        ax.spines[["top", "right"]].set_visible(False)
        ax.legend(frameon=False, loc="upper left")
    return fig


def depths(table):
    fig, ax = chart(
        "Circuit depth by message and compilation setting", "Layers including readout"
    )
    for k, color, marker in [("logical", BLUE, "o"), ("L1", RED, "s")]:
        t = table[table.setting == k]
        ax.scatter(range(len(t)), t.depth, label=k, color=color, marker=marker, s=25)
    for x in [3.5, 11.5]:
        ax.axvline(x, color="#b2bec6", lw=1)
    ax.set_xticks([1.5, 7.5, 19.5], ["Standard", "N = 3", "N = 4"])
    ax.set_xlabel("Messages in lexicographic order within each group")
    ax.yaxis.set_major_locator(MaxNLocator(integer=True))
    ax.legend(frameon=False, ncol=2, loc="upper left")
    ax.set_ylim(0, table.depth.max() + 3)
    return fig


def rates(labels, means, errors, title):
    fig, ax = chart(title, "Decoding success")
    ax.bar(labels, means, yerr=errors, color=BLUE, capsize=4, width=0.6)
    ax.set_ylim(0, 1.08)
    ax.yaxis.set_major_formatter(PercentFormatter(1))
    if len(labels) > 5:
        ax.tick_params(axis="x", rotation=60)
    return fig


def historical(frame):
    fig, ax = chart(
        "IBM Fez  /  thesis-reported results, three runs", "Mean success (%)"
    )
    labels = ["Standard", "GHZ, N = 3", "GHZ, N = 4"]
    ax.errorbar(
        labels,
        frame.mean_percent,
        yerr=frame.sd_pp,
        fmt="o",
        ms=8,
        capsize=6,
        color=BLUE,
    )
    ax.set(
        ylim=(91, 98),
        xlim=(-0.5, 2.5),
        xlabel="Error bars show one reported standard deviation",
    )
    for i, r in frame.iterrows():
        ax.text(
            i,
            r.mean_percent + r.sd_pp + 0.33,
            f"{r.mean_percent:.2f}%",
            ha="center",
            color=BLUE,
        )
    return fig
