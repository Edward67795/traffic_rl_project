# LLM-2: repairing G2 with ESBMC as the judge (E10.2)

One LLM gets the extracted model `env_core_v0.py`, the harness `h_G2.py` and ESBMC's G2
counterexample, and must return the smallest change that makes G2 hold. Each answer is checked
by `scripts/check_llm_repair.py round`, and a failure goes back in the fixed format of
`feedback_template.md`, in the same conversation, for at most five rounds.

## Inputs

- `round1/input.txt` is the exact first message. On 2026-12-11, before the run, it gained the
  sentence "Work only from the files and the output below: do not search the web, run code or
  open any link.", because the chat interface has no switch for web search.
- `round2/input.txt` is the feedback message, filled in from `feedback_template.md` with the
  values ESBMC reported for round 1.

## Run (2026-12-11)

Gemini (model shown as "Neon", high setting, in the web app), one temporary chat, no follow-up, and no web
search observed. `roundN/answer.md` holds each answer: a header, then the model's copy-button
output, saved from the clipboard without edits. The file in each answer is
`verification/esbmc/model/env_core_llmN.py`; only the code fence was removed.

| Round | Change to `env_core_v0.py` | h_G2, static program, K = 16 | Parametric G2, K = 20 |
|---|---|---|---|
| 1 | +3 lines: when the agent keeps the phase and the next interval would exceed `max_green`, switch; count the warmup | PASS (1.9 s) | FAIL: `delta_time=20, min_green=12, max_green=16`, actions `[1]` (confirmed in CPython) |
| 2 | +14/−7 non-blank lines: the switch moves into a helper `_switch_phase`, and `reset()` and `step()` switch in the per-second loop once `phase_duration >= max_green` | PASS (12.6 s) | PASS (25.2 s) |

- The loop stopped after round 2.
- The first answer was not the naive fix (F5), which switches once
  `phase_duration >= max_green` at a decision. It looks one interval ahead, like v1's FIX-1,
  but it validates no parameter. So it failed for `delta_time > max_green`, the configuration
  that our own first v1 also admitted.
- The second answer accepts every configuration and switches inside the decision interval
  instead. v1 does the opposite: it rejects configurations that cannot satisfy the timing
  properties.

## Regression

`check_llm_repair.py regression env_core_llm2.py` compares the final version with v0 on S1,
T1, T2, G1, G2, L1 and C1, with the L0 and the L1 stub, at the default parameters and K = 16.
The output is in `regression_env_core_llm2.txt`.

- 0 regressions: no property that holds for v0 fails for the final version.
- G2 and L1 are fixed on both stubs.
- With the static program, T2, G1 and C1 still fail, as on v0. The change does not take
  control of the light in `reset()` (F2), which the task did not ask for. The C1 and G1
  counterexamples show the same mechanism as v0's.
- **Comparing verdicts hides one change.** The T2 counterexample is eleven 0s: the agent never
  asks for a switch.
  - The static program shows EW green from 46 s.
  - At 60 s the new per-second switch fires on the controller's stale belief that NS is green.
    It turns the EW green yellow and then sets EW green again at 63 s.
  - On v0 the same actions do not violate T2.
  - See `raw/trace-T2-L1-*-eleven-0s.txt`, written by `trace_actions.py` from the harnesses
    that the regression run built in `verification/esbmc/build/`.
  - The root cause is still F2, but the repair adds a new input that reaches it.
- The regression check covers the default parameters only.
