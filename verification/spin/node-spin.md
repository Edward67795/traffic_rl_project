# SPIN maintenance context

Updated: 2026-12-19 (Asia/Shanghai).

The original S0-S6 workflow and its outcomes are consolidated in
EXPERIMENT_RECORD.md. README.md now addresses independent reproduction. Read
those files and the shared verification/properties.md before changing behavior.

Current formal table: 71 configurations, 46 PASS/25 FAIL; v0 21 PASS/25 FAIL,
v1 25 PASS. There are 20 finite counterexamples and five acceptance cycles.
The current patch rejects delta_time > max_green. The historical 72-row table
includes an older-patch v1 failure and is not the current result. Source replay
reproduced 11/20 finite targets; nine L0 prefixes did not. Ten scoped guided
review rounds were confirmed by Ke, with Codex assistance. These are not an
independent audit or an equivalence proof.

The December 19 delivery-layout rerun matched all verdicts, reached depths and
counterexample decision counts. All 14 monitor/classification tests, both
96-case reference comparisons and 44 v1 contract cases also passed. This used
the installed toolchain; it was not a new SUMO/ESBMC run or fresh-machine test.

Documentation was consolidated after Ke pulled the four remote commits.
Original drafts were backed up outside the repository and remain in Git history.
Execution code, baseline CSV, raw evidence, source and ESBMC files were not
changed. User-facing reproduction documents and filenames are English.

Do not commit, push, open PRs or merge automatically. Do not overwrite archived
results, silently broaden proof claims, or remove negative results/AI provenance.
Any new model/environment writer requires reassessing counter saturation,
yellow-direction structural guarantees, observation points and fairness.
