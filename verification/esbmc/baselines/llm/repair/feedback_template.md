# LLM-2 feedback for rounds 2-5

Fixed before any model answer was seen (E10.2b). Round 1 is `round1/input.txt`.

## Rules (not sent)

- Send round N (N = 2..5) in the same conversation as round 1, only when the previous version
  fails `h_G2` (STATIC_PROGRAM = True, K = 16) or the parametric G2 check
  (`h_G2_param_probe`), as `scripts/check_llm_repair.py round` reports. If both fail, send the
  `h_G2` counterexample. Stop after round 5.
- Send only a counterexample that `check_llm_repair.py` confirmed in CPython. One marked
  SPURIOUS is never sent.
- Fill in only what ESBMC reports: the harness and its settings, the parameters and actions
  from `ce_to_actions.py`, and the "Violated property" section verbatim, with the file path
  shortened to the file name.
- Add nothing else: no explanation of the counterexample, no hint about how to fix it, no
  other property or finding.
- If the previous answer has no complete file, send instead:
  `Please return the full modified file and a two-sentence explanation.`

Values for `{harness}`:

- `h_G2.py with STATIC_PROGRAM = True, K = 16`
- `parametric G2 harness: delta_time 1..20, min_green 0..12, max_green 5..16, yellow_time 3, K = 20`

## Message (sent)

```text
ESBMC still finds a violation of G2 in your version.
Harness: {harness}
Constructor parameters: delta_time={d}, yellow_time={y}, min_green={mn}, max_green={mx}
Counterexample actions, one per decision step: {actions}
ESBMC output, Violated property:
{violated_property}
G2 must hold for every parameter combination that the constructor accepts, not only for the
defaults. Return the full modified file and a two-sentence explanation. Do not change the harness.
```
