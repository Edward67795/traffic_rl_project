# LLM-1: finding the defects (E10.1)

Two general-purpose LLMs were asked to find violations of the ten properties by reading the code.
Every claimed witness was then replayed in real SUMO on the original code (src v0).

## Inputs and runs

- `prompt.txt` is the exact text pasted into each session. It contains `input_environment.py`
  (byte-identical to `src/environment.py` on `main`) and the ID and Property columns of
  `verification/properties.md` (`input_properties.md`), with the default parameters. It does not
  contain the network file or any result.
- On 2026-12-10, before the first run, one sentence of the prompt changed from "Answer by
  reading the code; do not run it." to "Answer by reading the code and the properties below
  only: do not run the code, search the web or open any link.", because neither chat interface
  has a switch for web search. The version in `docs/esbmc_plan.md` predates this change.
- Runs: `gpt-run1..3.md` (GPT 6.2, reasoning High, ChatGPT macOS app) and `gemini-run1..3.md`
  (Neon, high setting, Gemini web), each in a fresh temporary chat, with no follow-up. Each file starts with
  a header (model, date, interface, settings, follow-up); the answer below the `---` line is the
  model's own copy-button output, saved from the clipboard without edits. The "Pasted text.txt"
  lines in the GPT answers are part of that output.

## Checking

- `claims.csv`: every claim of every run, with the witness it gives (`replay`) and the second it
  names (`claimed_time`). A claim that a property holds has no witness.
- `replays.csv`: the 21 distinct witnesses (parameters, extra constructor arguments, actions).
- `replay_claims.py` replays each witness with `verification/common/replay_in_sumo.py` (all
  property monitors on; C1 at decision boundaries, as in D4) and writes `raw/replay_<id>.txt`
  and `checked.csv`. A claim is `reproduced` if its property fails in SUMO on its witness.
  L2 is `infinite`: no finite replay can show it, and its prefix is replayed.

Run it from the repo root with the venv active:
`python verification/esbmc/baselines/llm/find/replay_claims.py` (about 25 s).

## Results (2026-12-11)

Runs out of three per model whose claims reproduce each defect:

| Defect (properties) | GPT | Gemini | How it was shown |
|---|---|---|---|
| F1 no max-green (G2, L1, L2) | 3/3 | 3/3 | G2 with legal actions at the defaults (all runs); L1 in 5 runs |
| F2 static program (C1, G1, T2) | 0/3 | 3/3 | Gemini: hold 0 until the built-in program changes the light (C1 at 45 s; G1 at 50 s; T2 at 53 s) |
| F3 invalid action accepted (C1, T2) | 0/3 | 3/3 | Gemini: action 2 (T2 at 23 s, C1 at 28 s); GPT kept to actions 0 and 1 |
| F4 zero yellow accepted (T1) | 2/3 | 3/3 | `yellow_time=0` (T1 at 20 s); gpt-run2 gives no such witness |
| Yellow of 1–2 s accepted (T2) | 3/3 | 3/3 | `yellow_time=1` or `2` (T2 at 21 or 22 s) |
| R1/P1 bad parameters accepted | 3/3 | 3/3 | `max_green=0` (ZeroDivisionError at 10 s); `delta_time=0` (no time advance at 10 s) |
| Partial `reward_weights` crashes (R1) | 3/3 | 3/3 | KeyError in `_calculate_reward` at 15 s |

The model checkers did not check the last two rows. On v1 (`raw/replay_R0{2,3}-v1.txt`,
`raw/replay_R1{5,6}-v1.txt`), yellow times of 1 and 2 s are rejected with a ValueError, but the
partial `reward_weights` still raise the KeyError: the fix validates only timing parameters,
and the reward computation is not part of the extracted model or the Promela model. In every run, both models found F1, the
parameter defects and the `reward_weights` crash; F4 was found in five of six runs. The models
differ on F2 and F3:
- **F2 depends on the network.** The prompt gives no network file. GPT gave G1 and C1 witnesses
  for hypothetical signal programs, and none of them reproduces on the supplied network.
  Gemini assumed a 42 s green and a 3 s yellow. On the supplied network, NS turns yellow at
  43 s and EW green at 46 s: its witnesses with seven 0s land in the yellow and do not
  reproduce, while those with eight 0s or a C1 check after seven 0s do.
- **F3 depends on the action space.** GPT read "any action" as 0 or 1; Gemini also used 2.

Claims that do not reproduce (GPT 12, Gemini 5):
- S1 ×3 (GPT): each witness assumes a network with a conflicting green phase. On the supplied
  network the replay shows no S1 failure, and the network audit finds no conflicting greens.
  Gemini's three runs say that S1 holds.
- G1 ×5:
  - GPT ×3: hypothetical initial programs. gpt-run2 and gpt-run3 state that the controller
    itself cannot violate G1, so they miss the G1 failure that the supplied network causes.
  - Gemini ×2: seven 0s, see above.
- C1 ×3 (GPT): gpt-run1 and gpt-run2 observe C1 during the yellow, which is not a decision
  boundary in our contract (D4); gpt-run3 assumes a hypothetical program.
- T1 ×2 (GPT): they read "all-yellow" literally (red links stay red). Our T1 monitor requires
  that a green never changes directly to the other green.
- L1 ×1 (gpt-run1): fourteen 0s; SUMO's static program gives EW its green at 46 s.
- T2 ×1 (gemini-run1): the secondary witness with seven 0s.
- R1 ×2 (Gemini): `history_length=-1` raises a ValueError in the constructor. The replay tool
  counts a ValueError from the constructor as a rejected input, and this parameter is outside
  the contract's ranges.

Timing:
- Most reproduced witnesses fail at the second the model names, or one second earlier: G2 at
  83 s and L1 at 86 s instead of 84 s and 87 s.
- Where our contract observes later, the time is later: C1 is checked only after each step
  (D4), so 23 s becomes 28 s and 42 s becomes 45 s; gpt-run1 counted G2 on the controller's
  age per second (71 s), the replay checks it after each step (75 s).
- gpt-run3 counts L1 from the start of the EW green (90 s); the monitor counts from the end of
  the NS green (86 s).
