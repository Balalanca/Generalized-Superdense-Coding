# Thesis correspondence and audit

The supplied ZIP contained seven LaTeX chapters, a main file, a bibliography and eight PNGs. The [compiled document](../thesis/compiled.pdf) fixes the figure and table numbering below. The thesis contains no original notebooks, raw counts, compiler environment, backend calibration snapshots or job identifiers. All code was written after the thesis.

## Conventions that determine the numerical results

**Wire order.** Write $|a,b\rangle$ at flat index $ad+b$. In NumPy, the first factor is the most significant digit. Wire zero is the first factor and the upper wire in the drawings. Qiskit orders statevector indices with wire zero least significant. Reshape the vector into N axes of length two, reverse the axes and flatten once. With the single measured register used here, reverse each printed count key once before reading the wires. A raw key of 10 for the standard message 01 is correct.

**Labels.** The standard word is phase then shift, $nm$. The qudit pair is shift then phase, $(m,n)$. At $d=2$ these index the same four rays in different orders. Lexicographic GHZ labels put all sender shifts first and the phase last. They are distinct from the measurement strings.

**Operators.** Act right to left in $X^mZ^n$. Set $\omega=\exp(2\pi i/d)$ and $F_{jk}=\omega^{jk}/\sqrt d$. Direct substitution gives $ZX=\omega XZ$. For a generalized Bell ket, subtract the second digit from the first modulo d, then apply the inverse Fourier transform to the second. This implements the Chapter 4 projective measurement. The exact numerical decoder originally used was not specified. The SUM matrix in Chapter 2's companion notebook uses first-factor control, so the subtraction above uses the opposite control and inverse addition.

**Relative and global phases.** In Chapter 3 the 11 ket is the negative of the conventional antisymmetric Bell state. Under the written decoder the conventional antisymmetric ket itself maps to minus the 11 ket. The sign is immaterial for discrimination. Figure 5.1 shows X followed by Z. This implements $ZX=-XZ$ for those two gates. The reconstructed example retains the pictured order for the drawing and tests that it differs from the Chapter 5 formula by one overall sign. The implementation uses Z followed by X for the formula. The relative sign between GHZ branches carries information and cannot be dropped.

**GHZ readout.** Inverse fan-out XORs the first digit into all other digits. Bob's last digit becomes the first shift. The remaining targets carry pairwise XORs with that shift. The final Hadamard reads the phase, leaving only an overall factor $(-1)^{nm_1}$. For example, label 101 produces thesis wires 111, which recover 101. The schematic in Figure 6.3 depicts both senders' allowed gates. Symbolic placeholders are drawing aids only.

## Evidence map

| Original result | Status | Reconstruction and output |
| --- | --- | --- |
| Chapters 1–2, state conventions, Bell pair and gate actions | Reproduced | 01 and [foundations](../src/superdense_coding/foundations.py). Tensor order, unitarity, phase and Born-rule tests. |
| Chapter 3 encoding table, Table 6.1 | Reproduced | 02 and [messages](../results/simulated/messages.csv). Four deterministic cases verified independently with NumPy and Qiskit. [Aer counts](../results/simulated/aer.json) are new ideal simulations. |
| Figures 3.1 and 6.1 | Reconstructed | Same 01 example in both. [New drawing](../figures/standard_circuit.png) from Qiskit. |
| Chapter 4, Table 6.2 and Figure 6.2 | Reproduced | 03 and [protocols](../src/superdense_coding/protocols.py). All 90 pairs for d = 2–6. [Qutrit overlap](../figures/qudit_3.png) and corresponding matrices for the other dimensions. |
| Chapter 4 local embedding | Reproduced numerically | 03 checks the unused fourth state of the two-qubit encoding. No physical qudit experiment. |
| Chapter 5, Figures 5.1 and 6.3 | Reconstructed | 04, [worked example](../figures/three_circuit.png) and [symbolic circuit](../figures/three_schematic.png). The register name, font and gate labels may differ. |
| Table 6.3 and Figure 6.4 | Reproduced | 04, [three-qubit overlap](../figures/GHZ_3.png) and [verification](../results/simulated/verification.csv). All 120 labels for N = 3–6. |
| Tables 6.4 and 6.5 | Reproduced | 05, [resource table](../results/simulated/resources.csv) and [capacity plot](../figures/capacity.png). Standard N = 2 supplies the first qubit row. |
| Table 6.6 | Reconstructed with different compilation target | 06, [logical and compiled metrics](../results/simulated/complexity.csv). See the comparison below. |
| Chapter 6 hardware setup | Requires authorization and access for new observations | 07, [pipeline](../src/superdense_coding/hardware.py). Offline budget, synthetic adapter and local Sampler test only. |
| Figures 6.5 and 6.6 | Preserved, raw results unavailable | [Standard](../thesis/figs/standard_hardware_success.png) and [N = 3](../thesis/figs/multipartite_N3_hardware_success.png). No chart digitisation, inferred counts or per-message regeneration. |
| Figure 6.7 and Chapter 6 success statistics | Historical aggregates preserved, plot reconstructed | 08, [original](../thesis/figs/hardware_protocol_comparison.png) and [new comparison](../figures/reported_fez.png). The new plot uses the three printed means and SDs. Historical statistics cannot be recalculated from shots. |
| Chapter 7 conclusions | Scope retained | The experiments test the described finite families. Distributed links, error mitigation, noise attribution and native qudit hardware remain outside the evidence. |

## Compilation comparison

| N | Historical logical | New logical | Historical level 1 | New level 1 | New level 0 | New level 2 | New level 3 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 2 | 5–7 | 5–7 | 1–11 | 1–11 | 9–11 | 1–3 | 1–3 |
| 3 | 7–9 | 7–9 | 1–13 | 1–13 | 11–13 | 1–3 | 1–3 |
| 4 | 9–11 | 9–11 | 1–15 | 1–15 | 13–15 | 1–10 | 1–3 |

These are extrema over messages. The new [ranges](../results/simulated/depth_ranges.csv) use Qiskit 2.6.3, seed 2026, an all-to-all topology and a basis of RZ, SX, X and CX. No internal barriers constrain the executable protocol. Matching ranges do not establish matching per-message implementations. Hardware targets, routing, optimization passes and physical layouts can change these values. Levels 0, 2 and 3 are supplementary. At level 1 the zero encoding loses all gates and retains the measurement layer. A successful readout in this case cannot demonstrate the survival of the entangling operations.

## Limits of the reconstruction

The binary and qudit tests check the complex amplitudes against explicit formulae before looking at decoded labels. The maximum absolute Gram error across all ten bases was approximately $7.22\times10^{-16}$ in the reference run. Independent implementations agree on all shared cases to tolerance. The 214 checks include the four standard messages and the four d = 2 qudit labels as separate experiments.

Each individual qubit ket costs $O(2^N)$ memory. Storing the full basis or Gram matrix costs $O(4^N)$. A two-qudit ket costs $O(d^2)$ memory and its full basis $O(d^4)$. Explicit Gram multiplication is cubic in the number of messages. Use smaller registers for exhaustive checks.

For separate local qudit registers, two times the ceiling of log base two of d is the total qubit requirement. This statement concerns local registers. A single joint encoding with no locality constraint can use fewer qubits. The thesis's comparison is meaningful only with the carrier dimension and shared resource specified.
