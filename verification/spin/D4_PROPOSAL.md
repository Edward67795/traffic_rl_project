# Proposed shared D4 wording (not applied)

Both owners confirmed the following semantics in the supplied coordination
message. This file is SPIN-local preparation; properties.md remains unchanged
until authorized shared-contract editing.

## Proposed definition

C1 is checked only after each step() returns normally. Any yellow interval and
following delta_time seconds have completed. current_phase must belong to
{0,1};0 must match displayed NS green (signal code0), and1 displayed EW green
(code2). Intermediate yellow/ticks are not C1 observation points. Rejected
steps are not completed decisions and are checked separately. The ordinary
bounded suites do not add a C1 check immediately after reset(). ESBMC's v1
induction base additionally checks reset state, which is stronger and compatible.

Implementations: ESBMC h_C1.py (K16); SPIN properties.pml check_boundary().
Proposed C1 table cell: "After each normally completed decision; see D4 below."

## Integration note

Replace "depends on decision D4" and append the definition only with shared-doc
authorization. Historical raw logs/CSV notes saying D4 unavailable remain
historical; current semantics are recorded here and in MODEL_MAPPING.md.
