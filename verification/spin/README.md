# SPIN verification: reproduction guide

CSEE E6863 Formal Verification project. This directory contains Ke Lu's
SPIN/Promela verification of the traffic-signal control logic in
`src/environment.py`. It verifies a finite abstraction of the controller and
selected environment behavior, with nondeterministic agent inputs. It does not
verify the neural network, training performance or vehicle collision freedom.

## Results at a glance

| Version | Formal configurations | PASS | FAIL |
|---|---:|---:|---:|
| Original v0 | 46 | 21 | 25 |
| Repaired v1 | 25 | 25 | 0 |
| Total | 71 | 46 | 25 |

The failures include 20 finite counterexamples and five acceptance cycles.
They are expected findings in v0, not 25 distinct defects or test-run failures.
Rejected v1 inputs are checked separately; rejection is not a property PASS.
The December 19, 2026 reproduction matched all verdicts, reached depths and
counterexample decision counts. The largest stored-state count was 145,623.

## Required repository layout

This is the SPIN component of the joint repository, not a standalone project.
Keep it at `verification/spin/`. Run commands from the **repository root**.
The following unmodified joint-project files must accompany the final archive:

| Dependency | Purpose |
|---|---|
| `verification/properties.md` | Shared property catalogue and D4 observation points |
| `verification/esbmc/model/` | Read-only Python reference models, stub and v1 patch |
| `networks/` and `scenarios/` | Fixed network and routes |
| `src/` | Original controller for optional real-SUMO validation |
| `verification/esbmc/results/` and `verification/esbmc/baselines/llm/repair/` | Optional cross-tool comparison inputs |

Do not regenerate the network or patch the original `src/` in place. The v1
source validation applies the shared patch to a temporary copy.

## Install and check prerequisites

Formal verification requires Python 3, SPIN and a C compiler on PATH. The scripts
use Python's standard library. Recorded environment: macOS arm64, Python 3.13.7,
SPIN 6.5.2, Apple Clang 21.0.0. No SUMO, PyTorch, trained checkpoint or GPU is
needed for the formal suite.

```sh
brew install spin
spin -V
cc --version
python3 --version
```

If `cc` is unavailable on macOS, install Apple's Command Line Tools with
`xcode-select --install`. Versions different from the recorded toolchain can
change search depths or witnesses even when verdicts agree.

## Reproduce all formal results without changing the archive

Choose an output directory that does not already exist:

```sh
python3 verification/spin/scripts/reproduce.py \
  --output /tmp/spin-reproduction-NEW
```

Expected completion:

- Exit status 0; `rows: 71`.
- `matched_verdict_depth_ce: true`; no differences.
- Generated CSV: 46 PASS, 25 FAIL; no ERROR, UNKNOWN or TIMEOUT.
- Evidence: `summary.json`, `run.txt`, and `results/` in the new directory.

The script uses a fresh temporary code copy and the installed toolchain. It
compares results with `verification/spin/results/results.csv` and leaves that
baseline unchanged. Timings are measured again and need not be identical.
This is an isolated rerun, not an installation test on a fresh machine.
If the command exits nonzero, inspect `summary.json` and raw logs; do not label
an incomplete search PASS or change the expected verdict to suppress a mismatch.

## Inspect and replay archived evidence

```sh
python3 verification/spin/scripts/audit_results.py
python3 verification/spin/scripts/run_spin.py --list
```

The evidence audit should report 71 rows, 46 PASS, 25 FAIL, 20 finite witnesses
and five cyclic witnesses. It inspects saved outputs; it does not rerun SPIN.
Each row's `notes` starts with its evidence directory under this SPIN component.
Replay a concrete saved counterexample directory:

```sh
python3 verification/spin/scripts/replay_trail.py \
  verification/spin/results/raw/<case>-<timestamp>
```

Replace the placeholder with the directory recorded in the CSV. The replay
restores the recorded model/flags in a temporary directory. A failing assertion
or acceptance cycle is expected for a FAIL row. A pan exit status of zero alone
does not establish PASS.

## Additional checks

Use new output paths throughout:

```sh
PYTHONDONTWRITEBYTECODE=1 python3 verification/spin/scripts/test_verification.py
python3 verification/spin/scripts/check_traces.py --version v0 \
  --output /tmp/spin-v0-traces-NEW.json
python3 verification/spin/scripts/check_traces.py --version v1 \
  --output /tmp/spin-v1-traces-NEW.json
python3 verification/spin/scripts/check_v1.py \
  --output /tmp/spin-v1-contract-NEW.json
python3 verification/spin/scripts/check_liveness.py \
  --output /tmp/spin-fairness-controls-NEW
python3 verification/spin/scripts/explain_l2_counterexample.py \
  --output /tmp/spin-compact-cycle-NEW
```

Recorded defaults: 14 monitor/classification tests; 96 reference trace cases per
version (18,898 v0 records and 5,752 v1 records); 44 v1 contract cases
(16 accepted, 28 rejected). Fairness controls check premise feasibility and
intentional vacuity; they are not additional rows in the formal CSV.

To run selected searches directly:

```sh
python3 verification/spin/scripts/run_spin.py T1-v0-y0 G1-v0-L1 L2-v0-any-request
```

Unlike `reproduce.py`, direct `run_spin.py` runs update the working CSV and add
timestamped raw directories. Use a disposable repository copy for exploration.
The runner selects one property per search, runs `spin -a`, compiles `pan.c`,
and performs a full-state search. T2/L2 use acceptance-cycle detection; other
checks use safety mode. Default limits: depth 100000, memory 512 MB, timeout
120 seconds per subprocess. Exact commands and versions are in metadata.

## Optional real-SUMO validation

```sh
python3 -m venv /tmp/spin-sumo-venv-NEW
/tmp/spin-sumo-venv-NEW/bin/python -m pip install \
  -r verification/spin/requirements-sumo.txt
/tmp/spin-sumo-venv-NEW/bin/python verification/spin/scripts/validate_sumo.py \
  --output /tmp/spin-sumo-validation-NEW
/tmp/spin-sumo-venv-NEW/bin/python verification/spin/scripts/audit_network.py \
  --output /tmp/spin-network-audit-NEW.json
```

This requires local TraCI sockets and the pinned SUMO 1.28 environment. The
script sets SUMO_HOME. Current saved source validation has 38 positive cases
and 7,131 matching selected records, plus one expected L0 mismatch. Of 20
finite formal failures, 11 target violations reproduced; nine L0 prefixes did
not. Model FAIL and source replay outcomes remain distinct. Replaying finitely
many cycle repetitions does not prove infinite liveness.

## Scope and interpretation

The eight properties are S1, T1, T2, G1, G2, L1, L2 and C1. R1/P1 belong to the
ESBMC workflow. Defaults: delta 5 s, yellow 3 s, minimum green 10 s, maximum
60 s, warmup 10 s. L0 omits the autonomous signal program; environment L1
includes it until takeover. Environment L1 differs from bounded-wait property L1.

L2 uses three explicit premises: none, recurring legal requests, and recurring
requests when the internal minimum-green guard permits switching. No process
weak-fairness flag substitutes for these input assumptions. L2 extends finite
training episodes to an ongoing positive-time control loop.

C1 is checked only after a normally completed decision, per shared D4. S1 relies
on the restricted four-signal codebook and fixed-network audit. T2 combines
minimum duration, opposite successor and eventual completion; no sampled
yellow means a vacuous T2 PASS, while T1 detects a missing yellow transition.
PASS applies only to the selected finite model/configuration and assumptions.
Finite trace validation and guided human review do not prove source equivalence.

## Documentation and evidence map

| File | Contents |
|---|---|
| `MODEL_MAPPING.md` | Source abstraction, time, counters, v1 and observations |
| `FINDINGS.md` | Current matrix, defects, witnesses and interpretation |
| `SUMO_VALIDATION.md` | Current source-validation results and historical differences |
| `TOOL_COMPARISON.md` | 22 paired verdicts, measurement definitions and limits |
| `EXPERIMENT_RECORD.md` | Technical development record, failed attempts, review and AI use |
| `ESBMC_PROVENANCE.json` | Owner-confirmed provenance of comparison data |
| `results/results.csv` | Authoritative 71-row formal table |
| `results/raw/` | Original commands, versions, models, logs and witnesses |
| `results/snapshots/` | Historical source/result snapshots |
| `results/raw/delivery-validation-20261219/` | Delivery-layout rerun summary, transcript and auxiliary checks |
| `DELIVERY_MANIFEST.json` | Unchanged execution-input hashes and documentation consolidation |

All delivered filenames, current code comments and documentation are English.
Historical raw evidence is preserved byte-for-byte, including original paths,
timestamps and historical verdicts. Development drafts are not runtime dependencies; their substantive methods, failures,
review limitations and AI provenance are retained in EXPERIMENT_RECORD.md.
