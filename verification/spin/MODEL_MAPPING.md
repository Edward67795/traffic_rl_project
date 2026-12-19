# Controller-to-Promela mapping

## Verification target

`models/controller.pml` models the signal-control behavior of the original
Python controller, frozen at source commit `643ba4d`, and the current shared
`verification/esbmc/model/v1_fix.patch`. VERSION selects v0 or v1.
`models/properties.pml` contains monitors, request events and LTL formulas.
Vehicle dynamics, queues, rewards and neural-network internals are abstracted
away. Actions are nondeterministic 0/1, or -1/0/1/2 in the invalid-input scenario.

## State and transition correspondence

| Python/SUMO concept | Promela representation and reason |
|---|---|
| current_phase | Separate controller phase; invalid values preserved in v0 |
| Displayed signal | Code 0/1/2/3 for NS green/NS yellow/EW green/EW yellow |
| phase_duration | Internal controller age, separate from actual green age |
| _apply_action | Different action switches only when the minimum-age guard permits |
| Yellow loop | yellow_time simulated ticks; controller age does not increase |
| _set_phase | Valid target green, with v0 invalid-action fallback to NS |
| Regular decision interval | delta_time ticks increasing total time and internal age |
| reset and warmup | Ten ticks; v0 age remains zero and static program runs |
| TraCI takeover | Explicit signal writes disable the autonomous program |

One `tick()` represents one simulated second; individual assignments and guard
checks are not physical seconds. A switch normally takes yellow + delta seconds.
L0 suppresses autonomous switching. L1 includes the fixed 42/3/42/3 XML signal
program until explicit takeover, with 43 initial pre-step observations under the
recorded SUMO/stub sampling convention. This convention was compared with SUMO.

## Property mapping

| ID | Check and observation |
|---|---|
| S1 | Restricted codebook and fixed-network protected G/G conflict audit |
| T1 | Consecutive second samples cannot change directly between opposite greens |
| T2 | At least three sampled yellow seconds, opposite next green, eventual-green LTL |
| G1 | Displayed green age checked when that green ends |
| G2 | Displayed age per second plus internal age after completed decisions |
| L1 | Per-direction absence-of-green counters, including yellow and warmup |
| L2 | GF sampled_NS AND GF sampled_EW, conditional on the selected input premise |
| C1 | Internal phase 0/1 matches displayed code 0/2 after normal step return |

D4 excludes yellow/internal decision ticks, rejected decisions and an additional
check immediately after reset. The ESBMC v1 induction also checks reset as an
extra base case. L1 has finite bad prefixes and is implemented as bounded-wait
safety despite its placement in the catalogue's liveness group.

## Finite counters and liveness

Monitors saturate beyond their bad thresholds rather than wrap around: G2 at
max+1 and waiting at max+2*yellow+1. G1 uses the minimum-green threshold.
Controller age saturates at max+min+delta+1, beyond current control comparisons.
New age-dependent guards or a new fault model require reassessing this choice.
This is not a general mathematical proof of abstraction preservation.

L2 is checked with no premise, GF request0 AND GF request1, or GF eligible0 AND
GF eligible1. Eligibility is captured at input, before v1 forcing, when internal
age >= minimum. These are explicit LTL implications, not SPIN process fairness.
Separate feasibility controls rule out an impossible premise as the explanation
of the conditional PASS. Recurring requests allow arbitrarily long finite gaps,
so they do not imply bounded waiting. Real episode termination is omitted.

## Exact v1 changes

1. If age+delta > max, force the opposite action before the minimum-age guard.
2. Reject invalid actions before forcing.
3. Reject invalid timing, including delta > max, and require reachable switch
   points within [min,max] from both warmup age and a new phase's age zero.
4. Set NS green before warmup and count warmup in controller age.

The wide-delta rejection was aligned on December 7. Rejection terminates a
separate abstract outcome; it is not reported as successful normal control.
Five accepted v1 G2 probes are checked; this is not an all-parameter proof.

## Validation limits

Both versions matched 96 selected reference traces. Direct-source validation
matched 38 positive cases, with one expected negative L0 control. Ten human
review rounds covered the documented choices with Codex assistance. The current
transition rules prevent alternating yellow directions structurally; no separate
fault-injection monitor proves yellow-direction continuity for arbitrary signal
writers. None of these checks proves equivalence to all source/SUMO executions.
See EXPERIMENT_RECORD.md and SUMO_VALIDATION.md for evidence and qualifications.
