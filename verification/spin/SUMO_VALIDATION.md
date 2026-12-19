# Source and SUMO validation

## Current evidence

The current-patch direct-source run is retained in
`results/raw/alignment-20261207-sumo/summary.json` and its case records.
It executes the original Python controller with SUMO 1.28.0, applying v1 only
in a temporary source copy. Independent monitors in `scripts/validate_sumo.py`
do not import the extracted controller/stub.

- 38 positive source/model cases; 7,131 matching projected records.
- One deliberate L0 negative control mismatched as expected.
- 20 current finite formal counterexamples replayed: 11 target violations
  reproduced and nine L0 action prefixes did not reproduce their target.
- Network audit: all 14 signal indices mapped to request indices; no conflicting
  protected G/G pair in any of the four encoded phases.

The earlier run under `results/raw/s6-sumo-full/` used the older patch: 7,205
records and 12/21 target replays. Its extra witness is the old admitted wide-delta
v1 case. Those outputs remain historical evidence, not current results. The
historical `results/sumo-replay.csv` must be interpreted with this qualification.

## What was compared

The projection includes sampled signal, controller phase, projected controller
age, controller time and takeover status. Case data also retain actions, raw
source states, static phase/program metadata, first failures, version and input
hashes. Early v1 rejections mean equal numbers of cases need not have equal
numbers of samples.

At pre-step observations, the original static signal changes at 43/46/88/91 s.
The initial 43 observations are a sampling convention, not a change to the XML
42-second phase duration. L0 omits these autonomous changes and is not generally
a conservative abstraction for all source claims.

## Meaning of non-reproduction

SUMO may change the displayed green before the L0 model's held initial green
would violate a limit. Thus nine archived L0 finite prefixes do not show their
target error in the source. This does not cancel a model FAIL or establish a
source PASS. G1 can also be missed by L0 and found in the static environment.
A model can therefore be misleading in both directions.

Selected concrete demonstrations include a direct green switch with zero
yellow, overlong displayed green, bounded waiting, and the 28-decision G1
witness (EW green 136–145 s). The original wide-delta v1 witness only describes
the older patch; current v1 rejects that constructor input.

## Reproduction and limits

See README.md for pinned optional dependencies and fresh-output commands.
The validated source runtime used Python 3.13.7 and SUMO 1.28.0. The attempted
Python 3.12 installation was cancelled; it is not a completed source-validation
run. The December 19 final rerun repeated SPIN formal checks only, not SUMO.

Finite conformance supports the model but is not an equivalence proof.
Repeating a lasso finitely in SUMO does not prove infinite service/starvation.
Vehicle collisions, traffic efficiency, trained-policy behavior, other networks
and arbitrary parameter domains remain outside these claims. Guided human
review is recorded in EXPERIMENT_RECORD.md, with its AI assistance and limits.
