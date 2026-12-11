# Current patch alignment and regression (2026-12-07)

## Question and version

Does SPIN match the current shared FIX-1..4 patch after the user's merge at
`ceffe72`? The only reference-model semantic change is constructor rejection
when delta_time > max_green, after min/max validation and before switch-point
checks. Promela now preserves that order. No source, ESBMC, common-script or
shared-contract files were edited by the assistant. No Git mutations performed.

## Actual commands and completion criteria

Run from the repository root:

```sh
python3 verification/spin/scripts/check_v1.py --output verification/spin/results/raw/alignment-20261207-contract.json
PYTHONDONTWRITEBYTECODE=1 python3 verification/spin/scripts/test_verification.py
python3 verification/spin/scripts/run_spin.py --all
python3 verification/spin/scripts/check_traces.py --version v0 --output verification/spin/results/raw/alignment-20261207-traces-v0.json
python3 verification/spin/scripts/check_traces.py --version v1 --output verification/spin/results/raw/alignment-20261207-traces-v1.json
.venv/bin/python verification/spin/scripts/validate_sumo.py --output verification/spin/results/raw/alignment-20261207-sumo
python3 verification/spin/scripts/audit_results.py --output verification/spin/results/raw/alignment-20261207-audit.json
```

All commands exited 0. Expected criteria were matching reference traces,
completed formal searches or witnessed expected v0 failures, no unexpected
retained verdict changes, source conformance and consistent archived evidence.
Actual results:

| Evidence layer | Outcome |
|---|---|
| Formal matrix | 71 rows; 46 PASS, 25 FAIL; no UNKNOWN/TIMEOUT/ERROR |
| v1 admitted matrix | 25 PASS; 20 default legal-operation rows plus five G2 probes |
| Old/new comparison | All 71 retained verdicts unchanged; search depths may change with initialization statements |
| Input contract | 44 matches: 16 accepted, 28 rejected; delta>max rejected, equality admitted |
| Monitor/classification tests | 14 methods passed |
| v0 finite reference | 96 cases, 18,898 records matched |
| v1 finite reference | 96 cases, 5,752 records matched; includes early rejection |
| Full-source SUMO | 38 positive cases, 7,131 projected records match; one expected L0 mismatch |
| Finite FAIL source replays | 11/20 reproduce the target; nine L0 prefixes do not |
| Raw result audit | 71 rows checked; 20 finite and five cyclic witnesses |

The old 72-row, 46-PASS/26-FAIL dataset is frozen in
[pre-alignment snapshot](results/snapshots/pre-alignment-20261207-results.csv),
with matching historical sources under pre-alignment-20261207-model/scripts.
The current table and sources are frozen under alignment-20261207-* in snapshots.
Logs: [matrix](results/raw/alignment-20261207-matrix.txt),
[SUMO](results/raw/alignment-20261207-sumo.txt),
[summary](results/raw/alignment-20261207-summary.json),
[contract](results/raw/alignment-20261207-contract.json),
[audit](results/raw/alignment-20261207-audit.json).
Per-case timing, memory, depth, flags and hashes are linked from results.csv;
no resource comparison with ESBMC is inferred from single-run milliseconds.

## Rejected input is not property PASS

G2-v1-default-delta_gt_max used to exhibit a defect of the earlier patch.
Current source and Promela both reject its parameters before reset. It is no
longer an admitted property configuration and must not become a vacuous PASS.
check_v1.py retains the rejection evidence for static off/on. The full-source
[v1 wide-delta trace](results/raw/alignment-20261207-sumo/v1-wide-delta.json)
records ValueError('delta_time must be <= max_green'), one REJECT record and
no simulation samples. 11/20 versus the old 12/21 replay count reflects removal
of that historical v1 counterexample, not improved abstraction fidelity.
No existing raw runs or historical results were deleted.

## Confirmed D4 and remaining approval boundary

Both owners confirmed C1 after each step normally returns, after any yellow
and the following delta interval. current_phase must be 0/1 and match displayed
NS/EW (signal code 0/2). Do not check intermediate yellow/ticks. An exception is
not a completed decision; rejected input is checked separately. Neither bounded
suite adds a C1 check immediately after reset; ESBMC's additional v1 induction
base check is stronger and compatible. The shared properties.md still needs an
authorized edit to replace 'depends on decision D4'; it was not changed here.
Historical pending-D4 statements remain historical, not current ambiguity.

## Limits and next step

This is automated regression and finite source validation, not human approval
or a complete abstraction proof. No new isolated-copy reproducibility run or
new fairness-fixture suite was claimed at this checkpoint; the main L2 cases
were included in the full rerun. Source/model mismatch qualifications remain.
Human review is next: user inspects source/model, timing, properties/fairness
and representative finite/cyclic witnesses, records decisions, and reruns any
corrections. Then assemble the aligned ESBMC comparison and final report.

LLM provenance must reflect the teammate's clarification: Claude Code produced
the initial joint report draft; Codex assisted SPIN implementation, evidence
checking and wording. Do not retain 'initially drafted by Zehao' as an assertion
of human authorship. Record only human editing/review actually performed.
Meeting-specific requirements and LLM-1 execution status are not supplied by
this message and must not be inferred.
