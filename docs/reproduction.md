# Reproducing the investigation

The lost source code could not be recovered from the archive. Every Python file and notebook is a post-thesis implementation. The deposited sources remain the historical record.

## Environment

Use Python 3.13 in a fresh virtual environment. From a terminal with Git installed, run

```sh
git clone --branch v1.0.0 https://github.com/Balalanca/generalized-superdense-coding.git
cd generalized-superdense-coding
python -m venv .venv
```

Activate with `source .venv/bin/activate` in bash or `.\.venv\Scripts\Activate.ps1` in PowerShell. From the repository root run

```sh
python -m pip install -r requirements.txt
python -m pytest -q
python experiments/reproduce.py all
python experiments/notebooks.py
```

These commands need no IBM account. Initial dependency installation needs internet access. [requirements.txt](../requirements.txt) and [pyproject.toml](../pyproject.toml) pin the direct research dependencies. The post-thesis environment uses NumPy 2.5.5, Qiskit 2.6.3, Aer 0.18.4, Runtime 0.53.0, Matplotlib 3.11.2 and Pandas 3.1.2. The original software versions are unknown.

To explore interactively, install JupyterLab with `python -m pip install jupyterlab` in the same environment and run `python -m jupyterlab`. Each notebook starts from a clean kernel. In Colab, use a CPU runtime and run from the first cell. It fetches the public computation snapshot at `6649615` when outside a checkout, with core dependencies compatible with the host runtime. No personal Drive files or IBM credentials are needed. Start a fresh session if previous imports conflict.

## Individual workflows

| Command | Effect |
| --- | --- |
| `python experiments/reproduce.py ideal` | Recompute statevectors and all 214 message checks. Draw three circuits and ten squared-overlap matrices. Sample each standard message with 1,024 ideal Aer shots. |
| `python experiments/reproduce.py resources` | Count dimensions, capacities, payloads, carrier costs and registers. |
| `python experiments/reproduce.py complexity` | Recompile every N = 2, 3 and 4 message at levels 0 through 3. |
| `python experiments/reproduce.py historical` | Replot the reported mean and standard deviation from the historical CSV. |
| `python experiments/notebooks.py --save` | Execute all notebooks with separate kernels and overwrite their saved outputs. Omitting the flag preserves the archive. |
| `python -m superdense_coding.hardware plan` | Display the design and total shots offline. See [hardware](hardware.md). |

Run the exports in a clean checkout. They replace generated files in `figures/` and `results/simulated/`. PNG and PDF renderings can vary with fonts and platform. Interpreter and BLAS versions can affect the last few floating-point digits. Use absolute tolerance 1e-10 for comparisons. Values infinitesimally above one are unrounded floating-point diagnostics.

## Data dictionary

- [Historical Fez results](../results/historical/fez.csv) contain N, backend, number of repetitions, shots per message per repetition, optimization level, reported mean in percent and SD in percentage points. [Historical depth](../results/historical/depth.csv) gives minimum and maximum logical and compiled layers by N.
- [messages.csv](../results/simulated/messages.csv) records the family, size (d or N), message, decoded wire outcome in thesis order, recovered label, peak Born probability and verification result. Read binary strings as text. [verification.csv](../results/simulated/verification.csv) aggregates the number of messages, largest absolute complex Gram residual and smallest peak probability.
- Each NPZ file in [simulated](../results/simulated/) has `labels` in lexicographic order, `encoded` kets as complex rows, `gram` complex overlaps, `squared` real squared magnitudes and `probabilities` in decoded basis order. Use `np.load(path, allow_pickle=False)`. Sizes refer to d for qudit and N otherwise. [aer.json](../results/simulated/aer.json) maps standard messages to raw Qiskit keys and integer counts. The Aer and transpiler seeds are 2026.
- [resources.csv](../results/simulated/resources.csv) gives family, size, joint dimension, message count, capacity in bits, one-use fixed payload in bits, sent carrier count, bits per carrier, qubits per local register, total qubits with distinct registers and entropy across the receiver cut in ebits.
- [complexity.csv](../results/simulated/complexity.csv) gives N, message, logical or L0–L3 setting, layers including measurement, total gates and counts of one- and two-wire gates excluding measurement and barriers. [depth_ranges.csv](../results/simulated/depth_ranges.csv) reports group extrema.

## Original document

[original.zip](../thesis/original.zip) has SHA-256 `acf87a8b109c8887b1038ca2858ce33683407aa7ea90dc87b73fc425408f9833`. All 17 entries are also stored unmodified in [thesis](../thesis/). The [PDF](../thesis/compiled.pdf) is a new compilation from that source. From the repository root run `tectonic thesis/compile.tex`. Tectonic can fetch TeX resources on the first run. The wrapper supplies the missing text-font glyph for U+22EE in Chapters 4 and 6 using mathematical vertical dots. The original line breaks and overfull typesetting warnings have been left to the original document.
