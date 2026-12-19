# SPIN results and counterexamples

## Authoritative dataset

`results/results.csv` contains 71 admitted formal configurations: 46 PASS and
25 FAIL, no incomplete/error verdicts. v0 has 21 PASS/25 FAIL across 46 cases;
v1 has 25 PASS across 25 cases. Invalid inputs are checked separately.
A configuration is not a distinct defect. The same defect can fail multiple
properties/scenarios. The December 19 isolated rerun matched verdicts, depths
and counterexample decision counts without modifying this CSV.

The matrix consists of 28 v0 safety/timing cases, 12 v0 L2 cases, 20 v1 legal
normal-operation cases, six v0 G2 probes and five admitted v1 G2 probes.
Defaults and scenario encodings are documented in README.md.

## v0 ordinary results

| Property | default L0 | zero-yellow L0 | invalid actions L0 | static L1 |
|---|---|---|---|---|
| S1 | PASS | PASS | PASS | PASS |
| T1 | PASS | FAIL | PASS | PASS |
| T2 | PASS | PASS (vacuous) | FAIL | FAIL |
| G1 | PASS | PASS | PASS | FAIL |
| G2 | FAIL | FAIL | FAIL | FAIL |
| L1 | FAIL | FAIL | FAIL | FAIL |
| C1 | PASS | PASS | FAIL | FAIL |
| L2: none/request/eligible | F/P/P | F/P/P | F/F/P | F/P/P |

All 20 v1 normal-operation configurations PASS. Five admitted G2 probes also
PASS: dt7, max61, dt3max16, min0dt7 and min12dt1. The delta12/min0/max11
configuration is rejected by the current v1 constructor, not recorded as G2 PASS.

## Representative failures

- **Missing yellow (T1):** v0 can switch directly between greens with yellow=0.
  T2's conditional requirement is vacuous without sampled yellow; it does not
  supersede T1.
- **Internal versus displayed state (G1/C1/T2):** before takeover, SUMO's static
  program can change the light while the controller still records NS. SPIN's
  G1 witness has 28 started decisions: 27 zeros, then one. In SUMO, EW green
  starts at 136 s and ends at 145 s, only nine seconds below minimum ten.
- **Maximum green (G2):** missing forcing allows excessive age. In the static
  witness, the internal age fails while displayed age is only 29 s; do not call
  that witness a displayed 61-second green. G2 checks both quantities.
- **Bounded wait (L1):** absent green service exceeds max+2*yellow (66 default).
- **Request fairness (L2):** explanatory prefix [0,0,2,1,0], repeating [0,2,1,0].
  Invalid action 2 falls back to NS and resets the age. EW requests arrive too
  early and are blocked. Both legal requests recur every 26 seconds but EW
  never receives green. Eligible-request fairness excludes this cycle.

The explanatory compact lasso is different from the saved DFS witness. The
latter starts 36 cycle decisions and has 192 sampled cycle seconds. Neither is
claimed shortest. A finite replay illustrates a loop but does not prove an
infinite execution in real SUMO.

## Evidence and conclusions

Twenty FAIL rows have finite assertion counterexamples; five have cyclic
counterexamples. Row notes locate raw evidence. Each run retains commands,
versions, model snapshots, verifier output and, for FAIL, trails and witness JSON.
Counterexample length counts started decisions, including a partially completed
failing decision; it is not shortest-trace length.

Eleven of twenty finite targets reproduced in real SUMO; nine L0 prefixes did
not. These are supplementary source checks, not changes to the model verdicts.
No v1 result claims arbitrary parameter coverage or correctness of a trained
agent. R1/P1 and the naive-fix variant were not formally checked with SPIN.

The earlier 72-row table (46 PASS/26 FAIL) includes a v1 wide-delta configuration
accepted by an older patch. It remains in historical snapshots. The current
patch rejects it, which explains its removal from the admitted 71-row matrix.
It must not be described as an unresolved current v1 defect or hidden failure.
