# Experimental development and validation record

## Purpose and evidence policy

This record consolidates the SPIN technical process, including unsuccessful
attempts, model refinements, rejected inputs, human review and AI assistance.
It replaces overlapping planning/report-preparation documents in the submission
component. The original development files are retained separately in the
working project; raw scientific evidence and historical source/result snapshots
are included here unchanged. Consolidation does not erase negative results.

The shared property catalogue governs property meanings. Results are obtained
from actual tool output, not expected tables or AI-generated claims. A completed
search is required for PASS. ERROR, UNKNOWN and TIMEOUT are not successful
verification. The code parses pan diagnostics because an error trail can be
produced with process exit status zero.

## Development stages and retained outcomes

| Stage | Work and outcome |
|---|---|
| S0 | Inspected source/contract; installed and checked SPIN/compiler; exercised passing/failing safety and LTL examples |
| S1 | Built v0 abstraction; preserved action ordering, separate internal/display state and second-based observations; compared 96 finite reference cases |
| S2 | v0 S1/T1/T2/G1/C1: 20 checks, 14 PASS/6 FAIL; checked monitors and interpreted finite failures |
| S3 | v0 G2/L1: eight FAIL; checked 60/61-second green and 66/67-second waiting boundaries |
| S4 | v0 L2: 12 checks, seven conditional PASS/five FAIL; inspected acceptance cycles and fairness-premise feasibility |
| S5 | Added exact v1 patch semantics, invalid-input outcomes and selected G2 probes; initial 72-row table included one wide-delta v1 failure |
| S6 | Compared real source/SUMO, audited network mapping and evidence, completed scoped human review and tool comparison |
| December 7 alignment | Mirrored current delta > max rejection; reran 71 admitted cases, 46 PASS/25 FAIL; all 25 v1 cases PASS |
| December 14 repetition | Fresh temporary code-copy run matched all 71 verdicts/depths/CE counts; 47.477657 s on existing toolchain |
| December 19 repetition | Same comparisons matched; exit 0; 43.685478 s; maximum stored states 145,623 |

Stage numbers are work phases, not the shared property IDs. The current result
is the 71-row CSV. Historical 72/46/26 totals refer to the older patch, not a
second current dataset. v0 has 46 rows because it admits configurations that v1
rejects. Current v1 has 20 default legal-operation cases and five G2 probes.

## Problems and corrections

### Environment fidelity

The first environment abstraction (L0) modeled only controller writes. Real
SUMO also runs a static signal program until takeover. Non-reproduced finite
counterexamples and conformance differences motivated L1. L0 is not generally
a safe overapproximation: it both produces spurious source witnesses and misses
the displayed-green G1 defect. Current source replay reproduced 11/20 finite
targets; nine L0 prefixes did not. These outcomes remain visible in the evidence.

### Fix and parameter alignment

The older shared patch checked reachable switching points but accepted
 delta=12, min=0, max=11. A selected SPIN probe found that an observed green can
last a full 12-second decision and violate maximum 11. The updated shared patch
rejects delta > max. The Promela model originally lagged that patch; alignment
added the same rejection and reran affected checks. This is input rejection,
not a successful G2 execution. Historical failure logs remain retained.

The current contract suite has 44 cases: 16 accepted, 28 rejected, including
delta=max boundary cases and restart/warmup reachability. Selected probe PASS
results are not a proof over all accepted parameter combinations.

### Time, observation and monitor controls

An assignment step is not a simulated second. One model tick is one second.
Internal phase age, displayed green age and total elapsed time can differ.
In v0, warmup advances time but not internal age; yellow also does not increment
that age. Independent monitor controls exercise direct switches, short yellow,
wrong next green, infinite yellow, 9/10-second green, phase mismatch, excessive
waiting, depth exhaustion and a violation with process exit status zero.
The 14 recorded tests check behavior boundaries rather than duplicate the model.

A zero-yellow execution can satisfy conditional T2 vacuously; T1 is required to
catch the missing transition. Counter saturation must preserve threshold
violations and guards; wraparound would hide errors. CSV line-ending and
quoted `spin '-?'` handling were corrected during tooling development.

### Fairness and continuing executions

No agent fairness, recurring requests and recurring eligible requests are
separate experiments. Process scheduling fairness does not force both input
branches. In the invalid-action L2 cycle, legal EW requests recur too early to
switch after invalid inputs reset the age. Fairness-premise feasibility controls
are separate from property PASS rows. L2 extends finite training episodes to an
ongoing loop; this assumption is explicit, not a claim about a trained policy.

### Tool environment

A Python 3.12 Homebrew download repeatedly restarted and was cancelled; no
successful 3.12 SPIN-source validation is claimed. Actual runs used Python
3.13.7, SPIN 6.5.2, Clang 21, and pinned SUMO 1.28 for optional live validation.
The isolated reproduction uses the installed toolchain, not a freshly installed
computer. Search-only times differ from compile/generate/search totals.

## Human review: ten scoped rounds

Reviewer: Ke Lu, with Codex assistance in presenting code excerpts, recorded
traces and explanations. Ke confirmed each discussion. These were guided
walkthroughs, not an independent line-by-line audit or a mathematical proof
that the abstraction preserves every source behavior.

| Round | Accepted subject and qualification |
|---|---|
| 1 | Initialization, static takeover and warmup; v0/v1 internal age distinction |
| 2 | Action execution, blocked switches, yellow and regular decision timing |
| 3 | Current v1 validation order, forcing and switch-point reachability |
| 4 | S1/T1/T2 scope; yellow-direction continuity raised as Y1, initially deferred |
| 5 | G1/G2 displayed/internal time and threshold boundaries |
| 6 | Bounded waiting and normal-return C1 boundary observations |
| 7 | Static environment, sampling and finite saturation assumptions |
| 8 | L2 premises, feasibility, input/process fairness distinction and ongoing loop |
| 9 | Finite/cyclic witnesses, non-reproduction and aligned comparison limits |
| 10 | Y1 resolved structurally for the current fixed transition system |

Y1 resolution inspected every signal writer: initial state, static progression,
show_yellow and show_green. Static progression is 0→1→2→3→0. Explicit yellow
writes take over from static control; the following yellow interval only ticks
and cannot alternate directions. T2 separately rejects a same-direction next
green. This is a structural restriction of the model, not an independently
added yellow-direction monitor. New signal writers require reassessment.
No new experiments were run merely because a review round was accepted.

D4 was confirmed by both owners: C1 observes only normally returned decisions,
after yellow and delta seconds; not intermediate seconds, rejected steps or an
extra reset-only boundary. ESBMC's induction base also checks reset and is
compatible. The shared contract contains the final definition.

## Validation and cross-tool evidence

- 96 finite Python-reference cases per version: 18,898 v0 and 5,752 v1 selected
  records; v1 early rejections explain part of the record-count difference.
- Current direct-source/SUMO validation: 38 positive cases, 7,131 matched
  projected records, one expected L0 mismatch; 11/20 finite target replays.
- Fixed-network audit: 14 indices, no protected G/G conflicts in encoded states.
- 22 aligned ordinary ESBMC/SPIN configurations agree (15 v0, seven v1).
  K-bounded and exhaustive finite-model PASS are different guarantees.
- Largest formal search: 145,623 stored states, L2-v0-L1-request.

Raw evidence, snapshots and supplementary comparison/validation summaries
remain under results/. Source validation and comparison data retain their own
provenance and are not asserted to have been newly rerun on December 19.
The historical raw outputs may contain obsolete file paths or historical patch
claims; use their timestamp, hashes and the current summaries to interpret them.

## AI assistance and author responsibility

Under Ke's direction, OpenAI Codex assisted source inspection, construction of
the Promela model and monitors, scripts, tool execution, evidence organization,
and technical writing. Ke examined presented source excerpts and counterexamples
and confirmed the ten scoped review judgments. Ke supplied personal learning
reflections; Codex helped organize and translate them. Generated code was checked
with SPIN, monitor controls, reference comparisons and finite SUMO validation.
These checks support specific claims and do not establish general equivalence.

This repository-informed development session is not a clean-session LLM-1
trial and is not substituted for the separately collected LLM experiment.
The joint report discloses Claude Code assistance in drafting from both owners'
records; the ESBMC owner supplies their own contribution and AI-use account.
Human implementation hours, token costs, time saved and comparative productivity
were not measured. No productivity claim is inferred from code line counts.

## Remaining limitations and release status

No proof covers the full neural network, all SUMO environments or all accepted
parameter combinations. Trained-policy fairness, traffic efficiency under v1
and deployment/shield evaluation are unfinished. Source-equivalence and arbitrary
signal-writer faults are not proved. Formal FAIL, source mismatch and untested
cases are not removed to present a uniformly successful result.

This delivery organizes SPIN reproducibility materials. It does not certify the
teammate's experiments, replace either author's final report read-through,
create a final Git tag, merge a branch or submit the course archive.

## Delivery-layout validation (December 19)

A separate repository-layout copy of the exported component passed the saved
evidence audit (71 rows, 20 finite/five cyclic witnesses), all 14 monitor and
classification tests, both 96-case reference comparisons (18,898/5,752 records),
and the 44-case v1 contract comparison (28 rejected). These checks executed the
delivered code; the original repository and baseline CSV were unchanged.

The delivered component also completed all 71 formal searches from the separate
validation layout: exit 0, matching verdict/depth/CE counts, 43.641710 s.
Summary, run transcript and auxiliary JSON are retained in
`results/raw/delivery-validation-20261219/`. No new SUMO or ESBMC run was performed.

## Repository documentation consolidation (December 19)

Ke authorized applying the reviewed English delivery documents after pulling
the remote branch updates. Duplicate planning/report drafts, the old report
record and the non-English-named review document were consolidated here.
The original documents were backed up outside the repository before removal;
Git history also retains them. This is documentation consolidation, not removal
of negative findings or AI-use disclosures. Model/script bytes and the baseline
CSV/raw evidence were left unchanged. Scoped assistant guidance remains in
AGENTS.md, codex.md and node-spin.md, separate from the reproduction guide.

Joint-report references to the old spin/report.md, REVIEW_CHECKLIST.md and
internal final-report draft should be updated by the report owner to this file.
The joint report was not modified as part of this SPIN-only cleanup.
