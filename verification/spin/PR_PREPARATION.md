# SPIN pull-request preparation

## Status

Target: verification. Do not open/merge automatically. Before opening, commit
the current cleanup, fetch and merge the latest agreed verification branch
using GitHub Desktop, then inspect conflicts and any new reference changes.
The current local tracking ref may not yet include teammate PR14.

Completed: current patch alignment/regression, guided review,22 agreeing
paired verdicts, owner-confirmed ESBMC archive provenance, scoped AI guidance.
Shared D4 update remains pending a comment in the shared status document;
neither the user nor assistant has recorded posting that comment. Ask the
teammate to post/confirm it before editing properties.md.

## Proposed title

spin: verify traffic signal control with Promela and compare tool evidence

## Proposed description

Add the SPIN/Promela verification of traffic-signal control, with source mapping,
explicit time/fairness assumptions, reproducible runners and counterexamples.
The current shared v1 patch rejects delta_time > max_green; rejected inputs
are validated separately from normal-operation property results.

Validation:71 admitted configurations (46 PASS,25 FAIL; all25v1 PASS),44 input
contract cases,14 monitor/classification tests, finite reference traces and
38 full-source conformance cases plus a negative control.22 matched ordinary
ESBMC/SPIN verdicts agree, with distinct proof/resource scopes documented.
The user completed guided review with AI assistance; Y1 is resolved only
within the fixed transition-system scope, not an added arbitrary-fault monitor.

Review focus: prioritize the model, scripts, mapping, findings and review
records below. Most files in this PR are retained text logs and historical
source snapshots under results/raw and results/snapshots. Inspect selected
raw witnesses via results.csv and report.md rather than treating duplicate
snapshots as current implementation. No compiled binaries are intended.
Feature-added root AGENTS.md/codex.md are excluded; SPIN guidance is scoped
under verification/spin. Original src and ESBMC implementation are unchanged
by SPIN work. Shared D4 is not included yet; update this paragraph if/when
its authorized change is added.

## Current non-results review paths

This local draft lists 33 non-results paths. Recompute against the
latest PR base after merging; file counts may change.

- `verification/spin/AGENTS.md`
- `verification/spin/ALIGNMENT_20261207.md`
- `verification/spin/D4_PROPOSAL.md`
- `verification/spin/ESBMC_PROVENANCE.json`
- `verification/spin/FINDINGS.md`
- `verification/spin/LLM_USE.md`
- `verification/spin/MODEL_MAPPING.md`
- `verification/spin/PR_PREPARATION.md`
- `verification/spin/README.md`
- `verification/spin/REVIEW_CHECKLIST.md`
- `verification/spin/SPIN_REPORT.md`
- `verification/spin/SUMO_VALIDATION.md`
- `verification/spin/TOOL_COMPARISON.md`
- `verification/spin/codex.md`
- `verification/spin/models/controller.pml`
- `verification/spin/models/properties.pml`
- `verification/spin/node-spin.md`
- `verification/spin/report.md`
- `verification/spin/requirements-sumo.txt`
- `verification/spin/scripts/audit_network.py`
- `verification/spin/scripts/audit_results.py`
- `verification/spin/scripts/check_liveness.py`
- `verification/spin/scripts/check_traces.py`
- `verification/spin/scripts/check_v1.py`
- `verification/spin/scripts/compare_tools.py`
- `verification/spin/scripts/explain_l2_counterexample.py`
- `verification/spin/scripts/liveness.py`
- `verification/spin/scripts/replay_trail.py`
- `verification/spin/scripts/reproduce.py`
- `verification/spin/scripts/run_spin.py`
- `verification/spin/scripts/test_verification.py`
- `verification/spin/scripts/validate_l2_sumo.py`
- `verification/spin/scripts/validate_sumo.py`
