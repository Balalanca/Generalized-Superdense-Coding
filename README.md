# Generalized Superdense Coding in Higher-Dimensional and Multipartite Quantum Systems

*A computational investigation of quantum information encoding, higher-dimensional entanglement and multipartite communication protocols.*

**Victor Militaru** · Bachelor's thesis in Artificial Intelligence · University of Pavia · 2026

Thesis supervisor · [Giovanni Chesi](https://fisica.dip.unipv.it/it/ricerca/linee-e-gruppi-di-ricerca/fisica-teorica-della-materia/quantum-information), Quantum Information group, Department of Physics “Alessandro Volta”

[Thesis PDF](thesis/compiled.pdf) · [Computational notebooks](#notebooks) · [Thesis correspondence](docs/thesis-map.md) · [Reproduction guide](docs/reproduction.md)

## Research question

How many messages can a receiver distinguish when the senders operate only on their own share of an entangled state?

A Bell pair admits four orthogonal signals through operations on a single qubit. Increasing the local dimension expands the alphabet. Distributing the entanglement among several senders changes which local operations carry independent information. This study constructs the signal bases, decodes every label and compares the resources needed to implement each protocol.

**Provenance.** The original computational files were lost. This repository is a post-thesis reconstruction. The [supplied archive](thesis/original.zip) and its [LaTeX sources](thesis/main.tex) are preserved unchanged. The PDF was compiled from those sources. The Python code, notebooks and simulated outputs were created after the thesis. Historical IBM Quantum data are identified separately.

## Three signal bases

| Shared state | Local encoding | Messages | Payload capacity | Sent systems |
| --- | --- | ---: | ---: | --- |
| Bell pair | Alice chooses I, X, Z or XZ | 4 | 2 bits | 1 qubit |
| Maximally entangled qudit pair | Shift and phase powers | d² | 2 log₂ d bits | 1 qudit |
| N-qubit GHZ | One sender controls phase and shift, others control shifts | 2ᴺ | N bits | N − 1 qubits |

All three constructions saturate their joint Hilbert-space dimension under ideal joint decoding. For the GHZ state a phase flip on any one qubit changes the same relative sign. Allowing every sender a separate phase bit would give duplicate signals.

![Three-qubit circuit for shifts 1 and 0 and phase 1](figures/three_circuit.png)

*Chapter 5 example.* The drawing follows the original gate order. Its action differs from the written operator by a global sign. The [conventions audit](docs/thesis-map.md) derives the XOR readout and explains why reversing a Qiskit count key alone is insufficient for this protocol.

## Ideal verification

**214 of 214 cases decoded correctly.** The four standard labels, 90 qudit pairs for d = 2–6 and 120 multipartite labels for N = 3–6 were enumerated separately. NumPy and Qiskit agree on the qubit protocols. The qudit study uses numerical statevectors in dimension d².

The Gram matrix records the complex inner products between signals. Its largest absolute deviation from identity was approximately 7.22 × 10⁻¹⁶. The squared-overlap plots below show the resulting distinguishability.

| Nine qutrit-pair signals | Eight three-qubit signals |
| --- | --- |
| ![Qutrit pair](figures/qudit_3.png) | ![GHZ](figures/GHZ_3.png) |

[Per-message verification](results/simulated/messages.csv) · [Summary by dimension](results/simulated/verification.csv) · [Complex matrices](results/simulated/)

## Capacity and implementation cost

![Payload and per-carrier efficiency under different resources](figures/capacity.png)

Nine equiprobable messages have information content log₂ 9 ≈ 3.170 bits. They can carry three arbitrary binary digits in a single fixed-length use. A qutrit needs two qubits for a local binary embedding. Comparing it with a single qubit without accounting for this difference would overstate the gain. For GHZ, efficiency N/(N − 1) tends to one bit per transmitted qubit.

The [offline compilation study](results/simulated/depth_ranges.csv) reproduced the reported level-one depth ranges of 1–11, 1–13 and 1–15 layers using a fully connected reference basis. The original Fez configuration is unavailable. For trivial encodings, compilation can cancel the entangling operations entirely.

[Qudiv](https://github.com/Balalanca/Qudiv) is a separate, early-stage C++ project that extends the shift, phase and Fourier operators studied here to mixed-dimensional registers.

## Historical IBM Quantum experiment

The thesis reports three repetitions on `ibm_fez`, with 1,024 shots per message and optimization level 1.

| Protocol | Mean success | SD across runs |
| --- | ---: | ---: |
| Standard | 93.20% | 0.64 percentage points |
| Three qubits | 96.02% | 0.07 percentage points |
| Four qubits | 94.27% | 0.10 percentage points |

[Reported data](results/historical/fez.csv) · [Original comparison](thesis/figs/hardware_protocol_comparison.png) · [Reconstructed comparison](figures/reported_fez.png)

The historical raw counts are unavailable. These results describe three runs on a single processor, with possible compiler cancellations. They cannot establish an intrinsic reliability advantage or performance across a distributed link. No new hardware jobs were submitted for this reconstruction.

## Notebooks

Each notebook starts independently. Use a fresh Colab CPU runtime and run from the first cell. No personal Drive access is required.

| Notebook | Thesis chapters | Run |
| --- | --- | --- |
| [01 · Quantum information foundations](notebooks/01_quantum_information_foundations.ipynb) | 2 | [Open in Colab](https://colab.research.google.com/github/Balalanca/generalized-superdense-coding/blob/main/notebooks/01_quantum_information_foundations.ipynb) |
| [02 · Standard superdense coding](notebooks/02_standard_superdense_coding.ipynb) | 3 and 6 | [Open in Colab](https://colab.research.google.com/github/Balalanca/generalized-superdense-coding/blob/main/notebooks/02_standard_superdense_coding.ipynb) |
| [03 · Higher-dimensional superdense coding](notebooks/03_higher_dimensional_superdense_coding.ipynb) | 4 and 6 | [Open in Colab](https://colab.research.google.com/github/Balalanca/generalized-superdense-coding/blob/main/notebooks/03_higher_dimensional_superdense_coding.ipynb) |
| [04 · Multipartite superdense coding](notebooks/04_multipartite_superdense_coding.ipynb) | 5 and 6 | [Open in Colab](https://colab.research.google.com/github/Balalanca/generalized-superdense-coding/blob/main/notebooks/04_multipartite_superdense_coding.ipynb) |
| [05 · Information capacity and resource scaling](notebooks/05_information_capacity_and_resource_scaling.ipynb) | 3–6 | [Open in Colab](https://colab.research.google.com/github/Balalanca/generalized-superdense-coding/blob/main/notebooks/05_information_capacity_and_resource_scaling.ipynb) |
| [06 · Circuit complexity and transpilation](notebooks/06_circuit_complexity_and_transpilation.ipynb) | 6 | [Open in Colab](https://colab.research.google.com/github/Balalanca/generalized-superdense-coding/blob/main/notebooks/06_circuit_complexity_and_transpilation.ipynb) |
| [07 · Planning quantum hardware experiments](notebooks/07_quantum_hardware_experiments.ipynb) | 6 | [Open in Colab](https://colab.research.google.com/github/Balalanca/generalized-superdense-coding/blob/main/notebooks/07_quantum_hardware_experiments.ipynb) |
| [08 · Experimental results and comparative analysis](notebooks/08_experimental_results_and_comparative_analysis.ipynb) | 6–7 | [Open in Colab](https://colab.research.google.com/github/Balalanca/generalized-superdense-coding/blob/main/notebooks/08_experimental_results_and_comparative_analysis.ipynb) |

## Reproduce locally

Use an activated Python 3.13 environment in the cloned repository.

```sh
python -m pip install -r requirements.txt
python -m pytest -q
python experiments/reproduce.py all
python experiments/notebooks.py
```

[Source package](src/superdense_coding/) · [Experiment scripts](experiments/) · [Tests](tests/) · [Figures](figures/) · [Data dictionary and setup](docs/reproduction.md)

For a new experiment, start with `python -m superdense_coding.hardware plan`. This offline command displays the shot budget. The [hardware guide](docs/hardware.md) covers backend discovery, explicit submission approval, retrieval and aggregation. Access and costs depend on the IBM account.

## References and citation

The study builds on [Bennett and Wiesner (1992)](https://doi.org/10.1103/PhysRevLett.69.2881), [Werner (2001)](https://doi.org/10.1088/0305-4470/34/35/332), [Liu et al. (2002)](https://doi.org/10.1103/PhysRevA.65.022304) and [Bruß et al. (2004)](https://doi.org/10.1103/PhysRevLett.93.210501). See the [original bibliography](thesis/references.bib) and IBM's [Qiskit bit-ordering guide](https://quantum.cloud.ibm.com/docs/en/guides/bit-ordering).

Cite Victor Militaru (2026), *Generalized Superdense Coding in Higher-Dimensional and Multipartite Quantum Systems*, University of Pavia. For reconstructed results, include the repository commit used. [Citation metadata](CITATION.cff)

The [MIT licence](LICENSE) covers original reconstruction code only. No licence is granted here for the thesis, figures, prose, datasets or third-party material.
