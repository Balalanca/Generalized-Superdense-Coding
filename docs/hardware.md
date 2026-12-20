# IBM Quantum experiments

The original experiment used ibm_fez. Its present availability is unknown. Historical figures describe execution of complete circuits on a single processor. State preparation and decoding could cancel during compilation.

## Offline rehearsal

```sh
python -m superdense_coding.hardware plan
python -m pytest -q tests/test_execution.py
```

No command above accesses IBM. The test uses GenericBackendV2 and a local Runtime sampler for the interface check. An Aer warning about missing thermal relaxation parameters is expected for this synthetic backend. Neither that test nor the ideal Aer demonstration estimates hardware reliability.

## Optional new campaign

Only proceed after obtaining authorization to use hardware and reviewing your allocation and possible costs. Use the [IBM account setup guide](https://quantum.cloud.ibm.com/docs/en/guides/initialize-account) for a supported saved account or set `QISKIT_IBM_TOKEN` and, where required, `QISKIT_IBM_INSTANCE` in a private environment. Never put keys in a notebook or tracked file.

```sh
python -m superdense_coding.hardware list
python -m superdense_coding.hardware plan --sizes 2 3 4 --repetitions 3 --shots 1024 --level 1
```

Select an operational backend with at least four qubits. The following **submits real jobs** only after you replace BACKEND_NAME, supply credentials and explicitly provide the approval flag. Use a new directory per campaign.

```sh
python -m superdense_coding.hardware submit --backend BACKEND_NAME --sizes 2 3 4 --repetitions 3 --shots 1024 --level 1 --folder results/hardware/run01 --approve-hardware
```

The program compiles to the selected backend using a fixed transpilation seed. For each of nine batches it sends one circuit per message to [SamplerV2](https://quantum.cloud.ibm.com/docs/en/guides/get-started-with-sampler), records the job ID, then awaits the result. That is 84 circuit executions with a total of 86,016 shots. Shots alone do not predict billing. Three submitted repetitions need not have independent calibration errors.

## Retrieval and analysis

```sh
python -m superdense_coding.hardware retrieve --folder results/hardware/run01
python -m superdense_coding.hardware report --folder results/hardware/run01
```

Retrieval uses the saved IDs with [QiskitRuntimeService](https://quantum.cloud.ibm.com/docs/en/api/qiskit-ibm-runtime/qiskit-runtime-service). It never resubmits missing jobs. If interrupted before all submissions, compare plan.json with saved IDs and the IBM dashboard before authorizing any additional work. The report rejects incomplete planned campaigns.

Each N*-run*.json stores N, run, shots per message, level, labels, backend, software versions, seed, circuit metrics and final layouts in label order, local UTC request time, job ID and raw counts per message. Metadata do not constitute a calibration snapshot. The gitignored results/hardware directory keeps new experiments separate from reported aggregates.

For recovered files use an independent folder with one N*-run*.json per repetition. Required fields for reporting are `N`, `run` (one-based), `shots`, `level`, `backend`, `counts`. Counts map each thesis message to a dictionary of raw Qiskit register strings and integer frequencies. Confirm register wiring before import. Do not invent missing fields or mix campaigns. The report exports by_message.csv and by_protocol.csv with means, sample SDs and run counts, plus one plot per N and a comparison plot. Rates are fractions. A single run has undefined SD, left blank in CSV with no visible error bar.

The protocol statistic averages per-message success within a run before summarizing across runs. Error bars for new campaigns are sample SDs across runs. The divisor behind the historical error bars is unknown.
