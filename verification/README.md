# Verification workspace (CSEE 6863 final project)

Formal verification of the traffic-signal control logic in `src/environment.py`
(SUMO + DQN): ESBMC on the Python source (`esbmc/`), SPIN on a Promela model (`spin/`).
The property IDs, parameters and result format shared by both are in `properties.md`.

## Layout

```
verification/
├── README.md, properties.md
├── CLAUDE.md         # instructions for the Claude Code assistant (see the report's AI-use section)
├── common/
│   ├── sumo_env.py                # the real environment for replays and conformance tests:
│   │                              # v0 as checked out, v1 as a temporary patched copy
│   ├── replay_in_sumo.py          # replay an action sequence in real SUMO, check every property
│   └── reproduce_v0_findings.py   # stand-alone SUMO demo of F1-F4 on the original code
├── docs/             # esbmc_plan.md: the ESBMC plan (snapshot of 2026-11-09, translated into English)
├── esbmc/
│   ├── model/        # env_core_v0.py (extracted), env_core_v1*.py, traci_stub.py,
│   │                 # EXTRACTION.md (line map), v1_fix.patch (FIX-1..4 for src/),
│   │                 # env_core_llm1.py and env_core_llm2.py (the LLM repairs)
│   ├── harnesses/    # one ESBMC harness per property (h_<ID>.py)
│   ├── scripts/      # run_esbmc.py (suite runner), ce_to_actions.py, conformance_test.py,
│   │                 # py_sim.py, smoke_test.py, scaling_sweep.py, results_table.py,
│   │                 # check_phase_strings.py, param_sweep_maxgreen_fix.py, check_llm_repair.py
│   ├── baselines/    # Hypothesis tests and statistics; llm/ (find/, repair/) for the LLM study
│   └── results/      # results.csv, scaling.csv, hypothesis_stats.csv, raw/*.txt, figures
├── report/           # LaTeX source of the final report (main.tex, figures/) and the submitted
│                     # status report (status_report_submitted.tex)
└── spin/             # Promela models, scripts and results; README.md is its reproduction guide,
                      # EXPERIMENT_RECORD.md its development and validation record
```

## Setup (macOS arm64)

```bash
python3.12 -m venv .venv && source .venv/bin/activate
pip install eclipse-sumo==1.28.0 traci==1.28.0 sumolib==1.28.0 gymnasium numpy hypothesis mypy pylint matplotlib
export SUMO_HOME="$(python -c 'import sumo; print(sumo.SUMO_HOME)')"
brew install esbmc
```

## Reproduce the ESBMC results (repo root, venv active)

```bash
python verification/esbmc/scripts/smoke_test.py                 # expect: 14 of 14 cases ok
python verification/esbmc/scripts/check_phase_strings.py        # S1 part 2: no G/G conflict in the net file
python verification/esbmc/scripts/run_esbmc.py --all            # 33 entries -> esbmc/results/results.csv
python verification/esbmc/scripts/results_table.py              # Markdown summary of results.csv
python verification/esbmc/scripts/conformance_test.py --model v0 --level L1 --runs 30
python verification/common/replay_in_sumo.py --ce verification/esbmc/results/raw/G2-v0-L1.txt
python verification/common/replay_in_sumo.py --ce verification/esbmc/results/raw/R1-v0.txt --delta-time 0 --min-green 0 --max-green 0   # --ce reads only the actions
python verification/esbmc/scripts/scaling_sweep.py --exp K --ks 4 8 12 16 20 24 32 40   # every K plotted in fig_scaling_K.png
python verification/esbmc/scripts/scaling_sweep.py --plot       # -> esbmc/results/fig_scaling_K.png
pytest -q verification/esbmc/baselines/test_hypothesis.py       # v0: expect failures (bug-finding baseline; rates in esbmc/results/hypothesis_stats.csv)
MODEL=v1 pytest -q verification/esbmc/baselines/test_hypothesis.py   # expect: 5 passed
```

ESBMC runs use the models in `esbmc/model/` and do not depend on `src/`. The replay and
conformance scripts run the real environment through `common/sumo_env.py`: v0 is
`src/environment.py` as checked out (`src/` is never edited, decision D1), and v1 is a temporary
copy with `esbmc/model/v1_fix.patch` applied (`replay_in_sumo.py --src v1`,
`conformance_test.py --model v1`).

## Reproduce the SPIN results (repo root)

Needs SPIN, a C compiler and Python 3 on PATH (recorded runs: macOS arm64, SPIN 6.5.2, Apple
Clang 21, Python 3.13.7; `brew install spin`). SUMO is not needed for these checks.

```bash
python3 verification/spin/scripts/reproduce.py --output /tmp/spin-reproduction-NEW   # a new directory each time
```

The script reruns all formal cases in a temporary copy of the code and compares each verdict,
depth and counterexample length with `spin/results/results.csv`. Expected: 71 rows (46 PASS,
25 FAIL) and `"matched_verdict_depth_ce": true`; any difference makes it exit with status 1.
Prerequisite checks, the SUMO validation runs and the other auxiliary checks are in
`spin/README.md`.

## LLM study and report

The inputs, verbatim answers and checking scripts of the LLM study are described in
`esbmc/baselines/llm/find/README.md` (defect finding, with every claimed witness replayed in SUMO)
and `esbmc/baselines/llm/repair/README.md` (repair loop judged by ESBMC). The final report builds
from `report/main.tex`: run `tectonic main.tex` in `report/`, or use pdfLaTeX (the source is
ASCII only).

## Main results

| Version | Holds (K = 16 unless noted) | Violated, with a counterexample replayed in SUMO |
|---|---|---|
| v0 | S1, T1, T2, G1, C1 with the default parameters and the L0 stub | G2; R1 (`delta_time=0` or `max_green=0`); P1 (`delta_time<=0`); T2 and C1 with out-of-range actions; T2, G1, C1, G2, T1 (`yellow_time=0`) and L1 with the L1 stub (SUMO's static program). The L0-stub counterexamples for L1 and for T1 with `yellow_time=0` keep phase 0 past t = 43 s and do not reproduce in SUMO; their L1-stub counterexamples do. |
| v1 | S1, T1, T2, G1, G2, L1, C1 with the L1 stub; R1 for every accepted `delta_time` in 0..10 and `max_green` in 0..90 (the observation's divisions, right after construction); P1 for every accepted `delta_time` in -1..6 (K = 4, L0 stub); G2 for every accepted `delta_time` in 1..20, `min_green` in 0..12, `max_green` in 5..16; G2 and C1 for unbounded executions (one-step induction) | none |

Defects: F1 max_green never enforced; F2 SUMO's static program runs until the first switch;
F3 out-of-range actions accepted; F4 `yellow_time=0` accepted; F5 the naive max-green fix fails
when `max_green` is not a multiple of `delta_time`.
