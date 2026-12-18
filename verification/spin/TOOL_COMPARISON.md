# SPIN / ESBMC evidence comparison (2026-12-07)

## Result and provenance

From the supplied ESBMC CSV/raw logs and current SPIN CSV/run metadata,
**22 ordinary configurations pair and all 22 verdicts agree** (15 v0,
7 v1). Matching requires property, version label, delta/yellow/min/max,
legal/any input domain and static/no-static fidelity. This compares verdicts,
not identical proof obligations or independently established source equivalence.
SPIN data were rerun after merge ceffe72. ESBMC data are teammate-supplied
archived runs, not new local executions by the SPIN assistant. **The ESBMC
owner has confirmed the archived patch version.** Local history agrees:
PR #2 (`178d4e0`) introduced wide-delta rejection (env_core_v1 blob `6dd75b4`);
results were archived in PR #9 (`8424814`). This confirms the versioned patch,
not a retrospectively recorded per-run digest. PR #14 evidence was locally inspected on December8:35 CSV rows and all raw
verdict markers match; all28 ordinary regression verdicts agree with current
SPIN counterparts, including14 v1 PASS rows across L0/L1. This is inspection
of supplied logs, not a new ESBMC execution. These overlap the primary22 pairs
and must not be added as50 distinct cases.
See [confirmation](ESBMC_PROVENANCE.json).

- [Paired table](results/comparison-20261208-pr14/paired-results.md)
- [Full numerical data](results/comparison-20261208-pr14/paired-results.csv)
- [Input hashes and exclusions](results/comparison-20261208-pr14/summary.json)
- [Current SPIN alignment](ALIGNMENT_20261207.md)
- [Guided review](人工审核.md)

Reproduce this comparison, from repository root, using a new directory:

```sh
python3 verification/spin/scripts/compare_tools.py --output /tmp/spin-esbmc-comparison-NEW
```

Expected:22 pairs,22 agreeing verdicts and one unmatched ordinary ESBMC case.
This reads saved evidence; it does not execute SPIN, ESBMC or SUMO. Inputs and
script are hashed. Actual generation exited0. The exact 10 excluded ESBMC
rows and unmatched ordinary row are retained in summary.json.

## Comparable outcomes and different guarantees

| Question | SPIN evidence | ESBMC evidence | Reporting limit |
|---|---|---|---|
| Seven shared ordinary checks S1/T1/T2/G1/G2/L1/C1 | Exhaustive search of selected finite model | K=16, except G2-v0-L1 and L1-v0-L1 (K=20) |22 paired verdicts agree; PASS strengths differ |
| T2 | Duration/opposite-direction assertions plus eventual-green LTL | Finite monitor assertions |No claim ESBMC's finite assertion check proves eventual completion |
| L2 infinite service | Unconditional/request/eligible-request LTL modes |No ordinary L2 result |No fabricated cross-tool L2 agreement |
| R1/P1 runtime/time-progress checks |Not formally covered |Supplied bounded parameter checks |Do not invent SPIN rows |
| Parameterized G2 |Five admitted v1 probes PASS; wide-delta separately rejected |Symbolic parametric harness, K20; see actual harness for admitted domain |A few fixed probes are not the same as a symbolic range proof |
| Unbounded safety |Finite-state model exhaustive search |Supplied manual induction harness |Induction invariant covers controller age and phase/display consistency at boundaries, not by itself every per-second displayed-age observation |
| Naive repair F5 |No dedicated naive-version formal experiment |Supplied v1naive parametric failure |Do not claim SPIN ran this variant |

One ESBMC ordinary case has no matching SPIN formal row:
`T1-v0-y0-L1` (static program plus zero yellow). The SPIN matrix has T1/y0
at L0 and T1/static at yellow3, not their combination. It is not counted as
agreement/disagreement or silently substituted with another scenario.

The latest SPIN current dataset is71 configurations,46PASS/25FAIL; all25v1
admitted configurations PASS. Old72/46/26 figures remain historical. Distinct
configurations are not distinct bugs. Current finite real-source replay is
11/20 targets reproduced; nine L0 prefixes did not reproduce. These outcomes
remain separate from the formal verdict pairing.

## Resource and witness metrics

All numbers below describe only the22 paired archived configurations:

| Metric | Recorded range | Definition |
|---|---|---|
| SPIN verifier wall seconds |0.002543–0.013681 |pan subprocess only |
| SPIN generation+compile+verify seconds |0.335393–0.464632 |Sum of recorded spin -a, cc and pan search subprocesses; excludes help/replay |
| ESBMC wrapper wall seconds |0.810000–2.850000 |Timed wrapper/ESBMC call; includes front end and solving, excludes generated-harness build and auto-unwind discovery |
| SPIN pan actual memory MB |7.536000–8.122000 |pan's reported total actual memory, not process peak RSS |
| ESBMC peak RSS MB |128.000000–372.000000 |resource child peak RSS via supplied wrapper |
| SPIN stored states |278.000000–10738.000000 |Explicit-state stored-state count; not comparable to SMT variables |

No speedup or memory-reduction ratio is justified: timing boundaries, memory
measurement, model encoding, machine/run conditions and proof scope differ.
These are single-run descriptive measurements. State counts do not measure
ESBMC's symbolic state space. Per-case depth is not equivalent to BMC K.
Both witness columns count decision events, but search strategy, incomplete
failing decisions and cycle inclusion differ; neither tool's listed witness
is assumed shortest. Example: G1/static is10 ESBMC versus28 SPIN decisions,
with the same premature-green mechanism, not a contradiction.

## Baselines and modeling effort

The teammate supplied static-analysis classification and Hypothesis statistics
under esbmc/results. Static mypy/pylint warnings did not identify F1–F5 in the
supplied classification. Hypothesis default tests found G2 and waiting defects
in1/10 seeds each, static T2 in4/10 and invalid-action C1 in10/10, with200
examples per seed. The random-parameter test_G2_parametric found G2 violations
in10/10 seeds (200 examples per seed). These are the recorded tests/settings, not universal
capability claims or our independently rerun baseline experiment.

Current Promela physical lines: controller.pml231, properties.pml162. Lines are
an artifact-size measure, not human effort or semantic complexity. Human hours,
LLM token costs and time saved were not recorded and must remain unreported.
The modeling burden includes source translation, finite clock/environment
choices, monitor construction, fairness and source validation.

## Pending team decisions and report use

Use these tables as SPIN's evidence contribution. Joint comparison assembly is
now available; archived patch provenance is owner-confirmed. Final joint
report review and integration remain pending. The shared D4 definition is now applied to properties.md after explicit
authorization and confirmation of the shared-status comment. See [record](D4_PROPOSAL.md).
LLM experiment1/2 status must come from their owner; existing Codex assistance
is provenance, not an independent clean-session LLM experiment.
