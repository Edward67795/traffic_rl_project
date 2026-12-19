<!-- Snapshot of the ESBMC plan in the shared plan doc (rev 23, 2026-11-09).
     The shared doc has not been maintained since 2026-12-08; progress is recorded in the
     pull requests, and this snapshot is not updated either.
     Changed since the 11-06 snapshot: E10 rewritten after the TA's proposal feedback
     (LLM-1 bug finding, LLM-2 repair loop, LLM-3 record of LLM use); E10.1c now runs
     reset() and step() for parameter-only claims (Codex review of PR #12).
     2026-12-08: the Claude account name was replaced by the real name Zehao; nothing
     else changed.
     2026-12-11: this header no longer names a tab of the shared doc, and it notes that the
     LLM-1 and LLM-2 prompts gained one sentence against web search before their runs (see
     esbmc/baselines/llm/find/README.md and repair/README.md); the plan text is unchanged.
     2026-12-18: translated from Chinese into English for the submission. Commands, numbers
     and expected results are unchanged. Two corrections: the E11.1 remark that a PASS below
     the counterexample length "proves nothing" now says that it can miss the violation, as in
     the final report, and the E3.3 pointer to the induction harness now names E8.5. -->

# ESBMC plan (Zehao)

By 11/15, obtain the three counterexamples for G2, T1 and C1 in ESBMC and reproduce them in SUMO; by 11/29, finish the v1 fix and re-verify all properties. The full code is in the "ESBMC code" sub-tab.

&#91;embedded content: ESBMC verification loop · 6 steps, 1 decision\]

Of the 5 counterexamples from E6, 4 reproduce directly in SUMO. The G2 one does not, so we went through E7 once: add SUMO's static program to the stub and rerun the same harnesses.

## E0–E2 Environment and installation

These three steps are one-time setup, about 1 hour in all. All commands run in the macOS Terminal (zsh); the text after `#` is a comment, and it is fine to paste it along with the command.

### E0 Prepare the Mac

- [ ] **E0.1 Install the Xcode Command Line Tools** (they provide git and a C compiler)

```bash
xcode-select -p || xcode-select --install   # prints a path if installed; otherwise a dialog opens, click "Install"
git --version
```

Done when: `git --version` prints a version number.

- [ ] **E0.2 Install Homebrew** (used to install both ESBMC and Python)

```bash
brew --version || /bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
# run the next two lines only if Homebrew was just installed
echo 'eval "$(/opt/homebrew/bin/brew shellenv)"' >> ~/.zprofile
eval "$(/opt/homebrew/bin/brew shellenv)"
brew --version
```

Done when: `brew --version` prints a version number and `which brew` is `/opt/homebrew/bin/brew`.

- [ ] **E0.3 Install Python 3.12 and the GitHub CLI**

```bash
brew install python@3.12 gh
python3.12 --version     # expected: Python 3.12.x
gh auth login            # choose GitHub.com → HTTPS → Login with a web browser
gh auth status           # expected: Logged in to github.com
```

ESBMC's Python front end needs Python 3.10 or later, and macOS ships 3.9, so 3.12 is installed separately.

- [ ] **E0.4 Check the disk space**

```bash
df -h ~                  # the Avail column should show at least 8 GB
```

ESBMC and its dependencies take about 3 GB, most of it llvm; the Python environment plus SUMO take less than 1 GB. The actual usage is measured with commands in the "Cleanup" section at the end.

### E1 Clone the code, create the branch, set up Python

- [ ] **E1.1 Clone the repository**

```bash
mkdir -p ~/projects && cd ~/projects
git clone https://github.com/Edward67795/traffic_rl_project.git
cd traffic_rl_project
git log --oneline -1     # expected: 643ba4d add paper
```

- [ ] **E1.2 Create and push the `verification` branch, invite the teammate**

```bash
git switch -c verification
git push -u origin verification
```

Then, on the GitHub web page: repo → Settings → Collaborators → Add people, and enter the teammate's GitHub user name. The teammate can push only after accepting the invitation.

- [ ] **E1.3 Create the Python virtual environment, install SUMO and the tools**

```bash
python3.12 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install eclipse-sumo==1.28.0 traci==1.28.0 sumolib==1.28.0 gymnasium numpy hypothesis mypy pylint
echo 'export SUMO_HOME="$(python -c "import sumo; print(sumo.SUMO_HOME)")"' >> .venv/bin/activate
deactivate && source .venv/bin/activate     # makes SUMO_HOME take effect
sumo --version | head -1                    # expected: Eclipse SUMO sumo 1.28.0
```

`eclipse-sumo` 1.28.0 has a prebuilt package for macOS arm64 (macOS 15 or later), so SUMO needs no separate install. From now on, in every new terminal, first run `cd ~/projects/traffic_rl_project && source .venv/bin/activate`.

- [ ] **E1.4 Create the directory skeleton and make the first commit**

```bash
mkdir -p verification/docs verification/common \
  verification/esbmc/model verification/esbmc/harnesses verification/esbmc/scripts \
  verification/esbmc/baselines verification/esbmc/results/raw \
  verification/spin/models verification/spin/scripts verification/spin/results
cat >> .gitignore <<'EOF'

# verification workspace
.venv/
.hypothesis/
pan
pan.*
*.trail
_spin_nvr.tmp
EOF
```

Next, take only the three description files out of `verification_scaffold.zip` (the same package E3.1 uses; download it to `~/Downloads` first): `README.md` says how to reproduce all results, `CLAUDE.md` is the project guide for Claude Code (consistent with the AI collaboration protocol in "Overview and conventions"), and `properties.md` is the property catalogue. The rest of the code (including `reproduce_v0_findings.py` and `param_sweep_maxgreen_fix.py` from the previous round) goes in at E3.1.

```bash
unzip -o ~/Downloads/verification_scaffold.zip \
  verification/README.md verification/CLAUDE.md verification/properties.md -d .
```

```bash
printf '@verification/CLAUDE.md\n' > CLAUDE.md   # one line at the root: when Claude Code starts at the root, it loads verification/CLAUDE.md
git status --short    # should show only .gitignore, CLAUDE.md and ?? verification/; if .venv appears, stop and check .gitignore
git add .gitignore CLAUDE.md verification/README.md verification/CLAUDE.md verification/properties.md
git commit -m "common: scaffold verification workspace"
git push
```

The original `.gitignore` already ignores `*.log`, `logs/` and `build/`. So ESBMC's raw outputs are always saved as `results/raw/*.txt`; otherwise they would not be committed.

- [ ] **E1.5 (optional) Install the ESBMC plugin for Claude Code**

Start `claude` in the repo directory and enter, one after the other:

```text
/plugin marketplace add esbmc/agent-marketplace
/plugin install esbmc-plugin@esbmc-marketplace
```

This is ESBMC's official Claude Code plugin, with the `/verify` and `/audit` commands and an ESBMC usage reference. When steps are later handed to Claude Code, it can call ESBMC directly.

### E2 Install ESBMC

- [ ] **E2.1 Install with Homebrew (preferred)**

```bash
brew install esbmc
esbmc --version          # note the version number; it goes into the notes of results.csv
which esbmc              # expected: /opt/homebrew/bin/esbmc
```

The official formula provides a prebuilt package for Apple Silicon; it also installs dependencies such as llvm, boost and bitwuzla, and comes with two solvers, Z3 and Bitwuzla.

- [ ] **E2.2 Python front-end hello test**

```bash
mkdir -p /tmp/esbmc-hello && cd /tmp/esbmc-hello
cat > ok.py <<'EOF'
def main() -> None:
    x: int = nondet_int()
    __ESBMC_assume(x > 0 and x < 100)
    assert x + 1 > x

main()
EOF
cat > bad.py <<'EOF'
def main() -> None:
    x: int = nondet_int()
    __ESBMC_assume(x > 0 and x < 100)
    assert x != 42

main()
EOF
PY=~/projects/traffic_rl_project/.venv/bin/python
esbmc ok.py  --python "$PY"    # expected last line: VERIFICATION SUCCESSFUL
esbmc bad.py --python "$PY"    # expected: VERIFICATION FAILED, with x = 42 in the counterexample
cd ~/projects/traffic_rl_project
```

`--python` names the interpreter used to parse Python; without it, ESBMC uses the `python3` on PATH.

- [ ] **E2.3 Fallbacks if E2.1 fails (try them in order)**

| Option | How | When to use |
| --- | --- | --- |
| B Official release package | `curl -L -o esbmc-macos.zip https://github.com/esbmc/esbmc/releases/latest/download/esbmc-macos.zip`; after unzipping, run `xattr -dr com.apple.quarantine <dir>`; use `otool -L <dir>/bin/esbmc` to see which Homebrew dynamic libraries are missing, and `brew install` whatever is missing | brew's prebuilt package does not install |
| C Build from source | `git clone --depth 1 https://github.com/esbmc/esbmc.git ~/tools/esbmc-src && cd ~/tools/esbmc-src && ./scripts/build.sh -b Release -c 21`; the binary is `release/bin/esbmc` | a newer version than brew's is needed |
| D Docker | Install OrbStack (`brew install orbstack`) and use `esbmc-linux-armv8.zip` (statically linked, dependencies included) in an Ubuntu 24.04 container | nothing installs natively |

If you used B, C or D, write the actual path of `esbmc` into the Environment section of `verification/CLAUDE.md`.

## E3–E4 Smoke test and SUMO reproduction

E3 confirms that the ESBMC you installed supports every Python feature the model uses; E4 reproduces the v0 problems in real SUMO, as a reference for the counterexamples of E6. All the scripts below already run on ESBMC 8.6.0 + SUMO 1.28.

### E3 Add the code and run the smoke test

- [ ] **E3.1 Put the scaffold into the repo**

Unzip the `verification_scaffold.zip` I sent you into the repo root (the model, harnesses, patch and run\_esbmc.py are word for word the same as in the "ESBMC code" sub-tab; the full text of the other scripts is only in the zip), then commit.

```bash
cd ~/projects/traffic_rl_project && source .venv/bin/activate
unzip -o ~/Downloads/verification_scaffold.zip -d .
git switch -c esbmc/e3-scaffold
git add verification
git commit -m "esbmc: add model, traci stub, harnesses and runner scripts"
git push -u origin esbmc/e3-scaffold     # then open a PR to merge into verification
```

- [ ] **E3.2 Run the smoke test**

```bash
python verification/esbmc/scripts/smoke_test.py | tee verification/esbmc/results/raw/smoke_test.txt
```

The last line should be `13 of 13 cases ok` (I reran it on 11/4). Five lines are expected to be FAIL or ERROR: lines 4 and 8 confirm that ESBMC catches errors; lines 10–12 record known limitations: the element values of a concatenated list are imprecise (a spurious counterexample is reported), a method named `set` makes the front end fail, and a reachable `__ESBMC_cover` is counted as failed. If the brew version shows MISMATCH on a line, paste that line into the blockers table in "Overview".

- [ ] **E3.3 Remember these six ESBMC-Python rules** (all learned the hard way while getting this code to run; they are also material for the ease-of-use part of the report)

| Symptom | Cause | What this project does |
| --- | --- | --- |
| A 4-step harness takes Z3 more than 55 seconds | Python objects are encoded as structs, and merging branches creates an ite over the whole struct | Pass `--tuple-node-flattener` by default; solving drops to 0.03 seconds |
| The inner `range(self.delta_time)` is unrolled to the global bound | Constants in object fields are not propagated | `run_esbmc.py` computes each loop's `--unwindset` from `--show-loops`; unwinding assertions stay on, so a bound that is too small reports an error instead of a false PASS |
| String and dict operations blow the formula up beyond 6 GB | Strings are C character arrays, and every comparison unrolls a loop 14 times | At build time, 7 lines of string code in the model are rewritten into an integer encoding, and the S0 lemma harness proves the rewrite equivalent |
| A method named `set` gives `migrate expr failed: constant` | It clashes with the built-in `set` | Do not use `set` as a method name |
| A self-written `nondet_in()` gives `NameError: name 'in'` | `nondet_<type>` is treated as a built-in function | The helper is renamed `choose_int()` |
| `--k-induction` keeps only the base case, and the result is UNKNOWN | When a loop writes object fields through a pointer, the inductive step is switched off | A hand-written one-step induction harness (E8.5) |

### E4 Reproduce the v0 problems in SUMO

- [ ] **E4.1 Run the reproduction script**

```bash
python verification/common/reproduce_v0_findings.py . 2>&1 | grep -v -i "warning\|retrying" | tee verification/esbmc/results/raw/sumo_repro_v0.txt
```

Four sections of output are expected:

| Section | Key lines | Problem |
| --- | --- | --- |
| A | step 13: `phase_duration= 65 ... exceeds max_green`; from step 7 SUMO shows yellow / EW-green while `current_phase` is still 0 | F1, F2 |
| B | `env.current_phase=2, SUMO shows NS-green`; the signal goes NS-green → yellow → NS-green | F3 |
| C | `NS-green → EW-green` with no yellow in between | F4 |
| D | `EW-green@t=46[0] → yellow@t=51[online] → EW-green@t=54[online]` | F2 |

- [ ] **E4.2 Run the exhaustive parameter sweep for F5**

```bash
python verification/esbmc/scripts/param_sweep_maxgreen_fix.py | tee verification/esbmc/results/raw/param_sweep.txt
```

Expected: 48 failing configurations for `fix=none`, 24 for `fix=naive` and 4 for `fix=lookahead`; the 4 configurations listed on the last line are exactly the 4 on which lookahead fails.

- [ ] **E4.3 Commit**

```bash
git add verification/esbmc/results/raw
git commit -m "esbmc: record smoke test and SUMO reproduction of v0 findings"
git push
```

## E5 Modeling: v0 extraction, traci stub, conformance test

Model = the control logic of the original `environment.py` (kept line by line) + a SUMO stand-in that runs second by second. The conformance test shows that the L1 stand-in and real SUMO display the same signal every second (0 of 30 random action sequences disagree).

- [ ] **E5.1 Understand what each file does**

| File | Purpose |
| --- | --- |
| `esbmc/model/env_core_v0.py` | The control logic extracted from `src/environment.py` (commit `643ba4d`); each line is annotated with the original line number |
| `esbmc/model/traci_stub.py` | The SUMO/TraCI stand-in: three TraCI calls, a property monitor run every second, and the optional static program (L1) |
| `esbmc/model/EXTRACTION.md` | The extraction map: original line → model line → kind of change and reason |
| `esbmc/scripts/run_esbmc.py` | Concatenates stub + model + harness, applies the integer-encoding rewrite, computes the loop bounds, runs ESBMC and writes the CSV |
| `esbmc/scripts/py_sim.py` | Runs the same harness randomly in CPython, as a random-testing baseline |
| `esbmc/scripts/conformance_test.py` | Second-by-second conformance test of the model against real SUMO |
| `esbmc/scripts/ce_to_actions.py` | Extracts the action sequence and parameters from an ESBMC counterexample |
| `common/replay_in_sumo.py` | Plays an action sequence back in real SUMO and checks the properties with the same monitor code |

The extraction boundary: keep only the statements that read or write the control state (`current_phase`, `phase_duration`, `current_step`, `last_action`) or the traffic light. Features, rewards, pedestrians (off by default) and gym/numpy are removed; they do not affect the control state.

- [ ] **E5.2 Look over the integer-encoding rewrite**

When ESBMC runs, `run_esbmc.py` replaces 7 lines of string and dict code in the model with an integer encoding (table `INT_REWRITES`); the rest of the code is unchanged. The S0 lemma harness proves that the code before and after the rewrite is equivalent. The complete built file is `verification/esbmc/build/<id>.py`, which you can open directly.

```bash
python verification/esbmc/scripts/run_esbmc.py S0-strings-str    # expected PASS; my two runs took 23 s and 64 s, solving time varies
```

- [ ] **E5.3 Conformance test: L0 diverges, L1 does not**

```bash
python verification/esbmc/scripts/conformance_test.py --model v0 --level L0 --runs 30 2>&1 | grep -v -i "warning\|retrying"
python verification/esbmc/scripts/conformance_test.py --model v0 --level L1 --runs 30 2>&1 | grep -v -i "warning\|retrying"
```

Expected: `v0/L0: 10 of 30 runs diverge`, with the first divergence at second 43 (SUMO shows `yyyyrrryyyyrrr` while the model is still green); `v0/L1: 0 of 30 runs diverge`. The L0 divergence is how F2 was found; it corresponds to the environment refinement on the F-Soft slide of the lectures.

- [ ] **E5.4 Quick self-check in CPython**

```bash
python verification/esbmc/scripts/py_sim.py h_G2 --version v0 --trials 3000 --seed 7
```

Expected: `VIOLATION after 365 trials: AssertionError: G2: observed green longer than max_green`. This step does not depend on ESBMC; it confirms that the harness itself is written correctly.

- [ ] **E5.5 Commit**

```bash
git add verification/esbmc
git commit -m "esbmc: add conformance test results for L0 and L1 stubs"
git push
```

## E6 Verifying the v0 properties and replaying the counterexamples

With default parameters and the L0 stand-in, ESBMC proves S1, T1, T2, G1 and C1 within 16 decision steps and gives counterexamples for G2, L1, R1 and P1. With the parameter or action range opened up, T1, T2 and C1 have counterexamples too. Of the 5 counterexamples to replay, 4 reproduce unchanged in real SUMO; the remaining G2 one is a spurious counterexample caused by the overly coarse L0 environment model, which E7 handles.

- [ ] **E6.1 See what the suite contains**

```bash
python verification/esbmc/scripts/run_esbmc.py --list
```

Each entry is: ID, property, harness, model version, parameter overrides, ESBMC arguments, expected result. `@auto` means that the loop bounds are computed automatically.

- [ ] **E6.2 Run the 13 v0 entries**

```bash
python verification/esbmc/scripts/run_esbmc.py S1-v0 T1-v0 T1-v0-y0 T2-v0 T2-v0-any G1-v0 G2-v0 \
  L1-v0 C1-v0 C1-v0-any R1-v0 P1-v0 V0-cover-v0
```

The expected results follow. The times are from my measurements on a 2-core Linux machine; the M4 should be faster. Each entry is appended to `results/results.csv`, and the raw output is in `results/raw/<ID>.txt`.

| ID | Result | CE steps | Time | Notes |
| --- | --- | --- | --- | --- |
| S1-v0 | PASS | — | 3.7 s | Only the 4 legal signal states occur |
| T1-v0 | PASS | — | 3.7 s | With default parameters every change of direction passes through yellow |
| T1-v0-y0 | FAIL | 4 | 3.5 s | F4: with `yellow_time=0`, NS green turns directly into EW green |
| T2-v0 | PASS | — | 4.0 s |  |
| T2-v0-any | FAIL | 16 | 4.4 s | F3: an out-of-range action creates a false yellow in the same direction |
| G1-v0 | PASS | — | 4.3 s |  |
| G2-v0 | FAIL | 11 | 5.2 s | F1: keeping the phase all the time, the green seen by drivers lasts more than 60 s |
| L1-v0 | FAIL | 16 | 6.9 s | The other side of F1: one direction waits more than 66 s |
| C1-v0 | PASS | — | 2.7 s |  |
| C1-v0-any | FAIL | 8 | 2.8 s | F3: `current_phase` becomes 2 |
| R1-v0 | FAIL | — | 2.6 s | Division by zero when `delta_time=0` |
| P1-v0 | FAIL | 1 | 2.4 s | With `delta_time<=0`, a step does not advance time and the episode never ends |
| V0-cover-v0 | COVERED | — | 3.2 s | All 3 cover points are reachable, so the assumptions do not exclude the key behaviors |

Counterexample lengths are not guaranteed to be minimal, and the solver may give a different counterexample each time (I ran C1-v0-any twice: once 4 steps, once 8 steps). For the shortest one, lower the bound with `--harness ... --set K=<smaller>` until the result becomes PASS.

S1 has a second part: the four signal strings in the net file must not themselves make two mutually conflicting links `G` at the same time. This is a fact about the net file, so no ESBMC is needed; running a script once is enough:

```bash
python verification/esbmc/scripts/check_phase_strings.py
# expected last line: S1 part 2: PASS
# phase 0 has 6 G/g pairs and phase 1 has 2: all are left turns that must yield (g = permissive green), which SUMO allows
```

- [ ] **E6.3 Read one counterexample**

```bash
python verification/esbmc/scripts/ce_to_actions.py verification/esbmc/results/raw/G2-v0.txt
# {"actions": [0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0], "params": {}}
```

Step 2 requests a switch, but `phase_duration` is only 5, below `min_green`, so the request is refused. The phase is kept from then on, and by step 11 the NS green has been on for 10 seconds of warmup + 55 seconds = 65 seconds.

- [ ] **E6.4 Replay the counterexamples in real SUMO**

```bash
python verification/common/replay_in_sumo.py --ce verification/esbmc/results/raw/T1-v0-y0.txt --yellow-time 0
python verification/common/replay_in_sumo.py --ce verification/esbmc/results/raw/T2-v0-any.txt
python verification/common/replay_in_sumo.py --ce verification/esbmc/results/raw/C1-v0-any.txt
python verification/common/replay_in_sumo.py --ce verification/esbmc/results/raw/L1-v0.txt
python verification/common/replay_in_sumo.py --ce verification/esbmc/results/raw/G2-v0.txt
```

The script reads from the counterexample file which property is violated, and reports REPRODUCED only when that property really fails.

| Counterexample | Result in SUMO |
| --- | --- |
| T1-v0-y0 | `T1 REPRODUCED`, t=25 s |
| T2-v0-any | `T2 REPRODUCED`, t=100 s |
| C1-v0-any | `C1 REPRODUCED`, `current_phase=2` at step 8 |
| L1-v0 | `L1 REPRODUCED`, t=91 s |
| G2-v0 | `G2 NOT reproduced`: within the first 42 seconds SUMO's static program switched the light by itself, which kept G2 from failing. This is why E7 refines the environment |

R1 and P1 are configuration problems: their counterexamples have no action sequence to replay, and the parameter validation of E8 resolves them.

- [ ] **E6.5 Commit and tag**

```bash
git add verification/esbmc/results
git commit -m "esbmc: v0 results for S1-P1 with SUMO replays"
git push
# after the PR is merged, tag verification for the status review
git switch verification && git pull && git tag v0-findings && git push origin v0-findings
```

## E7 Environment refinement: adding SUMO's static program (L1)

With the stand-in switched to L1, ESBMC finds 3 counterexamples for F2 and replaces the spurious G2 counterexample with a real 13-step one; all 4 counterexamples reproduce in SUMO. This section is the material for the environment-modeling part of the report.

- [ ] **E7.1 Run 4 entries under L1**

```bash
python verification/esbmc/scripts/run_esbmc.py C1-v0-L1 G1-v0-L1 T2-v0-L1 G2-v0-L1
```

| ID | Result | CE steps | What the counterexample shows |
| --- | --- | --- | --- |
| C1-v0-L1 | FAIL | 7 | Always keep 0; at step 7 SUMO already shows yellow while the controller believes NS is still green |
| G1-v0-L1 | FAIL | 9 | The EW green given by the static program is on for only 4 seconds before the controller's "switch" cuts it |
| T2-v0-L1 | FAIL | 10 | The yellow is followed by EW green again, the same direction as before the yellow |
| G2-v0-L1 | FAIL | 13 | The controller's own `phase_duration` reaches 65 |

- [ ] **E7.2 Replay in SUMO**

```bash
for id in C1-v0-L1 G1-v0-L1 T2-v0-L1 G2-v0-L1; do
  python verification/common/replay_in_sumo.py --ce verification/esbmc/results/raw/$id.txt 2>&1 | tail -1
done
```

Expected: all four lines are `... REPRODUCED in SUMO`.

- [ ] **E7.3 Explain this clearly (for the report)**

1. The L0 stand-in assumes that "the light shows only the state the controller set". Under this assumption, the G2 counterexample from ESBMC does not hold in SUMO.
2. The conformance test (E5.3) shows L0 and SUMO diverging from second 43, because `reset()` never calls `_set_phase()`, so SUMO's static tlLogic keeps running.
3. With the static program added to the stand-in (L1), the conformance test shows 0 divergences; ESBMC finds counterexamples for F2 itself, and the new G2 counterexample holds in SUMO.

This is the counterexample-guided environment refinement described on the F-Soft slide of the lectures: the spurious counterexample comes from the environment model, and it can only be discovered by replaying the counterexample in the real system.

- [ ] **E7.4 Commit**

```bash
git add verification/esbmc/results
git commit -m "esbmc: L1 stub results for F2 (static program) with SUMO replays"
git push
```

## E8 v1 fix, parametric verification, unbounded proof

The four fixes of v1 make all 9 properties pass with the L1 stand-in; none of the v0 counterexamples reproduces in the patched SUMO environment. The parametric harness rejects the "obvious" fix, and the hand-written induction harness proves G2 and C1 for any number of steps.

### E8.1 The four fixes

| ID | What changes | Fixes |
| --- | --- | --- |
| FIX-1 | Look-ahead in `_apply_action`: when `phase_duration + delta_time > max_green`, force a switch to the other phase | F1 |
| FIX-2 | `raise ValueError` if the action is not 0 or 1 | F3 |
| FIX-3 | Constructor checks: `delta_time>=1`, `yellow_time>=3`, `0<=min_green<=max_green`, `delta_time<=max_green` (added on 11/6 after the Codex review), and both the first green and the later greens have a possible switch point within `[min_green, max_green]` | F4, F5, R1, P1 |
| FIX-4 | `reset()` calls `_set_phase(0)` before the warmup and counts the 10 warmup seconds in `phase_duration` | F2 |

The second half of FIX-4 cannot be dropped: taking over the light without counting the warmup makes the first green actually last 70 seconds. Only the stub's "green time seen by drivers" version of G2 catches this.

- [ ] **E8.2 Apply the fix to `src/` (per D1; skip this step if (b) is chosen)**

```bash
git switch verification && git pull && git switch -c src/v1-fixes
git apply verification/esbmc/model/v1_fix.patch     # changes only src/environment.py, about 50 lines
git diff --stat                                       # expected: 1 file changed
python verification/esbmc/scripts/conformance_test.py --model v1 --level L1 --runs 30 2>&1 | tail -1
# expected: v1/L1: 0 of 30 runs diverge from SUMO
git commit -am "src: enforce max_green with look-ahead, validate actions and parameters, take control at reset"
git push -u origin src/v1-fixes                      # mention the teammate in the PR description as a reminder to update the Promela v1
```

- [ ] **E8.3 Run the 9 v1 entries (L1 stand-in)**

```bash
python verification/esbmc/scripts/run_esbmc.py S1-v1 T1-v1 T2-v1 G1-v1 G2-v1 L1-v1 C1-v1 R1-v1 P1-v1
```

Expected: all PASS. My times were 3–36 seconds; the slowest is L1-v1.

- [ ] **E8.4 F5 experiment: hand the parameters to ESBMC too**

```bash
python verification/esbmc/scripts/run_esbmc.py G2param-v1naive G2param-v1
python verification/esbmc/scripts/ce_to_actions.py verification/esbmc/results/raw/G2param-v1naive.txt
```

`h_G2_param` makes `delta_time∈[1,20]`, `min_green∈[0,12]` and `max_green∈[5,16]` all nondeterministic (widened on 11/6; previously \[1,7\] and \[11,16\]). Expected:

- `G2param-v1naive` FAILs. The exact parameters may differ from run to run; my two runs gave `d=7, mn=3, mx=12` (1 step) and `d=7, mn=0, mx=15` (7 steps). What they share is that max\_green is not a multiple of delta\_time. Taking the first: the first green starts at 10 seconds, the naive check `10 >= 12` is false, and the next step is at 17 seconds.
- `G2param-v1` PASSes (34 seconds on my side; 21 seconds before the range was widened).

The naive version is correct at the default parameters 5/60 (60 is a multiple of 5), so a model with fixed constants only would accept it. This is the most convincing result of the ESBMC half.

The other direction must go into the report too: the Codex automatic review of PR #1 pointed out that the original v1 did not reject `delta_time > max_green`. For example, with `delta_time=20, min_green=0, max_green=10`: the first step switches, the new phase then runs for 20 seconds, and G2 is violated. The old harness could not draw this combination, because `delta_time` went only up to 7 and `max_green` was at least 11. After the ranges were widened, the old v1 FAILs within 7 seconds (counterexample `d=17, mn=0, mx=16`, 1 step); with the `delta_time <= max_green` check added, it PASSes. Lesson: parametric verification holds only for the parameter ranges you choose.

- [ ] **E8.5 Unbounded proof: a hand-written one-step induction**

```bash
python verification/esbmc/scripts/run_esbmc.py G2ind-v0 G2ind-v1
```

`h_G2_ind` checks two things: ① the invariant Inv holds after `reset()`; ② from any state that satisfies Inv, one step keeps Inv. Inv is: `0 <= phase_duration <= max_green`, `current_phase` is 0 or 1, and the light shows this phase's green and is already online. If both hold, G2 and C1 hold for any number of steps.

Expected: `G2ind-v1` PASS (about 3 seconds); `G2ind-v0` FAILs in the base case, because after reset the v0 light is not yet under the controller's control (F2). ESBMC's own `--k-induction` is not used: it switches off the inductive step here (see E3.3).

- [ ] **E8.6 The v0 counterexamples no longer hold on v1**

On the patched branch, replay the counterexamples of E6/E7 once more:

```bash
for id in G2-v0-L1 L1-v0 C1-v0-L1 T2-v0-L1 C1-v0-any; do
  python verification/common/replay_in_sumo.py --ce verification/esbmc/results/raw/$id.txt 2>&1 | tail -1
done
```

Expected: all five lines are `NOT reproduced`. The last line is `C1 NOT reproduced in SUMO (other violations: ValueError)`: v1 raises `ValueError: action must be 0 or 1` at the first out-of-range action, -1. In addition, `--yellow-time 0` fails at construction with `ValueError: yellow_time must be >= 3`. I reran these six on a patched copy, and the output is exactly this.

- [ ] **E8.7 Commit and tag**

```bash
git add verification/esbmc/results
git commit -m "esbmc: v1 results, parametric G2 (F5) and inductive proof of G2/C1"
git push
# after merging into verification
git switch verification && git pull && git tag v1-verified && git push origin v1-verified
```

## E9–E10 Baselines: static analysis, Hypothesis, LLM tools

Static analysis reports 14 mypy errors and several pylint warnings on `environment.py`, but finds none of F1–F5. With 200 examples, Hypothesis finds G2 in only 1 of 10 seeds. ESBMC finds it every time and can prove that v1 no longer has the problem.

### E9 Static analysis (the simple static analysis tool the course asks for)

- [ ] **E9.1 Run mypy and pylint**

```bash
mkdir -p verification/esbmc/results/static
python -m mypy src/environment.py --ignore-missing-imports > verification/esbmc/results/static/mypy.txt
python -m mypy src/environment.py --ignore-missing-imports --strict > verification/esbmc/results/static/mypy_strict.txt
python -m pylint src/environment.py --disable=C0301,C0103 > verification/esbmc/results/static/pylint.txt
tail -1 verification/esbmc/results/static/*.txt
```

Expected on v0 (the `main` branch): 14 mypy errors by default and 28 with `--strict`; pylint 9.48/10.

- [ ] **E9.2 Classify the warnings** (fill in this table; it is the data for the static-analysis row of the report)

| Warning | Line | Category | Notes |
| --- | --- | --- | --- |
| mypy `"None" has no attribute "copy"` | 410 | False positive | `_get_instant_features()` always assigns `prev_queue_counts` first |
| mypy: signature of `reset` incompatible with `gymnasium.Env.reset` | 570 | Real, low severity | API mismatch; does not affect the control logic |
| mypy implicit Optional (`seed: int = None` and similar) | 570 | Style | How the type annotation is written |
| mypy: `int` assigned to a `None` type | 667 | Style | `last_action` starts as None |
| pylint W0612 unused variable `departed` | 699 | Real, low severity | Read but never used |
| pylint W0201 attribute defined outside `__init__` | — | Real, low severity | `phase_states` is defined only in `reset()`; calling `step()` first raises AttributeError |
| F1–F5 | — | Missed | Static analysis does not check functional correctness (the weakness on the static-analysis-tools slide of the lectures) |

### Random-testing baseline: Hypothesis (FV vs testing)

- [ ] **E9.3 Run PBT on the same properties**

```bash
pytest -q verification/esbmc/baselines/test_hypothesis.py                 # v0: some tests fail, and which ones varies between runs
MODEL=v1 pytest -q verification/esbmc/baselines/test_hypothesis.py        # expected: 5 passed
MODEL=v1naive pytest -q verification/esbmc/baselines/test_hypothesis.py   # expected: test_G2_parametric fails
python verification/esbmc/baselines/hypothesis_stats.py --seeds 10 --max-examples 200
```

The last command runs 10 seeds on v0, counts how many times each bug is found and writes `results/hypothesis_stats.csv`. My results:

| Test | Seeds (of 10) that found the bug |
| --- | --- |
| G2 (always keep) | 1 |
| L1 (starved direction) | 1 |
| T2 (static program) | 4 |
| C1 (out-of-range action) | 10 |
| G2 parametric | 10 |

G2 needs about 11 consecutive steps without a switch request, which random generation rarely hits; the parametric and out-of-range-action bugs are shallow and are found every time. This table goes straight into the FV-vs-testing part of the report.

### E10 LLM tools (requested by the TA on 11/9)

The TA's reply to the proposal: "Lets add one more non-verification tool and some LLM tool use as well." E9 covers the non-verification tools: mypy/pylint static analysis and Hypothesis property-based testing. The LLM part has three pieces: LLM-1 asks LLMs to find bugs and fills the LLM column of the comparison table; LLM-2 asks an LLM to fix a bug and re-verifies the fix with ESBMC; LLM-3 records the LLMs already used in the project. The division of work follows D2: LLM-1, LLM-2 and the ESBMC part of LLM-3 belong to Zehao; the SPIN part of LLM-3 belongs to the teammate.

Leak-prevention rules, for both LLM-1 and LLM-2:

- The LLM under test may see only the inputs listed below; it must not get access to the repo, CLAUDE.md, this doc or any result. The repo is public, so web search must be off.
- Do not use Claude Code in VS Code (CLAUDE.md lists F1–F5), nor an ordinary claude.ai chat with memory on; use an incognito chat, a new ChatGPT session with memory off, or the API.
- Archive every answer verbatim, with the date, the model name and the version.

#### E10.1 LLM-1: let LLMs find bugs

- [ ] **E10.1a Prepare the inputs (for Claude Code)**

Put two files under `verification/esbmc/baselines/llm/find/`: `input_environment.py`, the verbatim output of `git show main:src/environment.py`; and `input_properties.md`, the English descriptions of the 10 properties from `properties.md`, without the ESBMC, SPIN, v0 and v1 columns, because the v0 column is the answer.

- [ ] **E10.1b Run the LLMs (you, by hand)**

2–3 models (e.g., Claude, GPT, Gemini), 3 new sessions each; each time paste the same prompt plus the two input files, and save the answer as `find/<model>-run<N>.md`.

```text
Below is the environment class of a reinforcement-learning traffic-signal controller that runs
in the SUMO simulator (environment.py), and the properties it should satisfy (properties.md).
Treat the RL agent as arbitrary: at every decision step it may choose any action.
Default parameters: delta_time=5, yellow_time=3, min_green=10, max_green=60.
For each property, decide whether it can be violated. If it can, give a concrete witness:
the constructor parameters, the action sequence, and the simulated second at which the
violation appears. If it cannot, explain why in one or two sentences.
Answer by reading the code; do not run it.
```

- [ ] **E10.1c Check every claim (for Claude Code)**

Extract the counterexamples of each answer into `find/claims.csv` (model, run, property, parameters, action sequence, claimed time), then replay each one in real SUMO with `replay_in_sumo.py`, passing the parameters through its `--delta-time`, `--yellow-time`, `--min-green` and `--max-green` options. Claims that involve only parameters (e.g., `delta_time=0`) must also really run `reset()` and a few `step()` calls; constructing the object is not enough: the v0 constructor checks nothing, and the division by zero appears later, when the state is computed (`_get_state()`, `_get_temporal_derivatives()`); P1 needs `current_step` compared before and after `step()`. R1 and P1 are outside the monitors of the replay script, so whether a `ZeroDivisionError` is raised and whether time advances must be judged separately. A claim counts as found only if it reproduces; then map it to F1–F4 and R1/P1. F5 is a problem of the fix method and does not exist on v0; it is left for LLM-2.

| Defect | Model A (found in how many of 3 runs) | Model B | Hypothesis (10 seeds) | ESBMC |
| --- | --- | --- | --- | --- |
| F1 max\_green not enforced |  |  | G2 1/10, L1 1/10 | Found |
| F2 static program |  |  | 4/10 | Found (L1 stand-in) |
| F3 out-of-range action |  |  | 10/10 | Found |
| F4 yellow\_time=0 |  |  | Not tested | Found |
| R1/P1 invalid parameters |  |  | Not tested | Found |
| False alarms (claimed but not reproduced) |  |  | — | 3: 2 under L0, identified by replay; 1 Homebrew front-end bug |

#### E10.2 LLM-2: let an LLM fix the bug, with ESBMC as the judge

This is step 4 on the Agentic Synthesis Loop slide of the lectures. Each round is saved under `verification/esbmc/baselines/llm/repair/round<N>/`.

- [ ] **E10.2a Round 1: give only the fixed-parameter counterexample (you, by hand)**

Send the LLM `env_core_v0.py`, `h_G2.py`, the Violated property section of `results/raw/G2-v0.txt` and the output of `ce_to_actions.py`. The leak-prevention rules above apply, and do not hint at look-ahead.

```text
You are given a traffic-signal controller (env_core_v0.py), a verification harness (h_G2.py),
and a counterexample from the ESBMC bounded model checker showing that property G2
("no green phase lasts longer than max_green seconds") is violated.
Propose the smallest change to env_core_v0.py that makes G2 hold. Return the full modified
file and a two-sentence explanation. Do not change the harness.
```

Save the answer as `verification/esbmc/model/env_core_llm1.py`, then have Claude Code re-verify it with `h_G2` (L1 stand-in, K=16) and `h_G2_param`. `run_esbmc.py` currently accepts only v0/v1/v1naive, so first add an option that names a model file.

- [ ] **E10.2b Later rounds: send the parametric counterexample back**

When `h_G2_param` FAILs, send the parametric counterexample (`d`/`mn`/`mx` and the action sequence) back to the same session and ask for a version that holds for all legal parameters; save it as `env_core_llm2.py` and repeat, for at most 5 rounds.

- [ ] **E10.2c Regression and record**

Run the final version on S1, T1, T2, G1, G2, L1 and C1 (L1 stand-in), and record:

| Metric | What to record |
| --- | --- |
| Rounds | How many rounds until `h_G2_param` PASSes |
| Is the first version naive | Whether round 1 used `phase_duration >= max_green`, i.e., the F5 form |
| Regression | Whether the final version broke any other property |
| Code change | Number of `diff` lines |

#### E10.3 LLM-3: record the LLMs already used in the project

| Tool | What it did | Human checks | Evidence |
| --- | --- | --- | --- |
| Claude (claude.ai chat) | Wrote the plan; extracted the model; wrote the first versions of the harnesses, stub and scripts | Every conclusion re-checked by a SUMO replay or in CPython; the conformance test checks that the model agrees with SUMO | This doc; PR #1 |
| Claude Code (VS Code) | Ran E1–E12.1 on the M4 and opened the PRs; found the Homebrew ESBMC try bug from values that cannot appear in a counterexample | Zehao reviews every PR; Codex reviews automatically | PR #3–#11 |
| OpenAI Codex (automatic PR review) | When reviewing PR #1, pointed out that v1 did not reject `delta_time > max_green`, which our parametric harness missed because its range was too narrow. PR #1 got 3 comments in all and PR #12 one more (the checking method of E10.1c would underestimate the LLMs' detection rate); all 4 were valid | After the range was widened, ESBMC reproduced it within 7 s; with the check added it PASSes | Review comments on PR #1 and #12; PR #2 |
| OpenAI Codex (teammate) | Wrote the Promela model and the SPIN scripts | `check_traces.py` compares against the Python reference model | For the teammate to add: which parts were generated, how many hand edits, how many model errors the comparison caught |

Done when: the table is filled in, and section 3 of the report has a paragraph on the LLM-assisted workflow.

- [ ] **E10.4 Commit**

```bash
git add verification/esbmc/baselines/llm verification/esbmc/model/env_core_llm*.py verification/esbmc/results
git commit -m "esbmc: LLM bug finding (LLM-1) and repair loop (LLM-2), E10"
git push
```

## E11–E12 Experiment data, report and slides

E11 produces the data for the performance row of the comparison table; E12 writes all results into the ESBMC chapter of the report and the slides. The English draft is already in the "Report and presentation" tab; fill its \[TODO\] marks with your measurements on the M4.

### E11 Scaling experiments

- [ ] **E11.1 Effect of the bound K**

```bash
pip install matplotlib                                              # needed only for the plot
python verification/esbmc/scripts/scaling_sweep.py --exp K          # G2-v1, L1-v1, G2-v0-L1, K=4…24
python verification/esbmc/scripts/scaling_sweep.py --plot           # → results/fig_scaling_K.png (the figure for the report)
```

The results go into `results/scaling.csv` and are not mixed into `results.csv`. On my side a full round takes about 12 minutes, of which L1-v1 at K=24 alone takes 315 seconds; for a first rough look, add `--ks 4 8 12 16`.

&#91;embedded content: results/scaling.csv · E11.1 measurements, K = 4…24, one run per point\]

G2 takes about 5 seconds longer for every 4 more steps; L1 has to track the waiting counters of both directions, and its time grows 7-fold from K=16 to K=24. Memory always stays under 330 MB. In the same round, G2-v0-L1 PASSes at K=4, 8 and 12 and FAILs only from K=16, because the counterexample needs 13 steps. When the bound is below the counterexample length, a PASS from BMC can miss the violation; this belongs in the limitations paragraph of the report.

- [ ] **E11.2 Effect of the parameter range**

```bash
python verification/esbmc/scripts/scaling_sweep.py --exp param      # upper bound of max_green: 16 / 20 / 24
```

| max\_green range | K | Naive fix | Look-ahead fix (v1) |
| --- | --- | --- | --- |
| 11…16 | 20 | FAIL, 3.4 s | PASS, 21.6 s |
| 11…20 | 24 | FAIL, 4.2 s | PASS, 34.8 s |
| 11…24 | 28 | FAIL, 4.1 s | PASS, 64.7 s |

delta\_time ∈ \[1,7\] and min\_green ∈ \[0,12\] stay fixed. The time to find a counterexample hardly grows with the range; the time to prove that there is none roughly doubles for every 4 added. This table was measured before `h_G2_param` was widened on 11/6; `D_HI` now defaults to 20, so rerunning `--exp param` will be slower; go by your own measurements.

- [ ] **E11.3 Solver comparison (on the Mac only)**

```bash
python verification/esbmc/scripts/scaling_sweep.py --exp solver     # detects which solvers this esbmc includes
```

The brew-installed ESBMC includes Z3 and Bitwuzla (E2.1); the script runs G2-v1 and L1-v1 once each at K=16. My version was built with Z3 only, so there are no reference numbers for this item; go by your results.

- [ ] **E11.4 Commit**

```bash
git add verification/esbmc/results/scaling.csv verification/esbmc/results/fig_scaling_K.png verification/esbmc/results/raw
git commit -m "esbmc: scaling experiments (bound, parameter range, solver)"
git push
```

### E12 Results summary, report and slides

- [ ] **E12.1 Generate the results table**

```bash
python verification/esbmc/scripts/results_table.py > verification/esbmc/results/results_table.md
```

When an ID was run several times, the last run counts; ad-hoc runs are left out. Expected: 31 rows, all with `ok` in the last column.

- [ ] **E12.2 Figures and tables for the report**

| Figure or table | Source |
| --- | --- |
| Verification loop diagram | The diagram at the top of this tab |
| v0/v1 results table | `results_table.md` |
| Table of counterexample reproductions in SUMO | Output of E6.4, E7.2 and E8.6 |
| Time against K | `fig_scaling_K.png` |
| Hypothesis detection rates | `results/hypothesis_stats.csv` |

- [ ] **E12.3 Write the ESBMC chapter**: edit the English draft in the "Report and presentation" tab, replacing \[TODO\] with the M4 measurements.
- [ ] **E12.4 Make your own slides**: follow the presentation outline in the same tab.
- [ ] **E12.5 Last PR and tag**

```bash
git switch verification && git pull
git tag final && git push origin final       # before 12/23, after both of us have merged
```

## E13 Cleanup: free the Mac's disk space after the project

This is about disk space. ESBMC and SUMO use memory (RAM) only while they run, and it is released when the process ends; for a stuck process, use `pkill -f esbmc` or `pkill -f sumo`. Do not reverse the order: first make sure that everything is on GitHub, then delete. The teammate's SPIN cleanup is in the SPIN tab.

- [ ] **E13.1 Confirm that everything is pushed and the submission materials are saved elsewhere**

```bash
cd ~/projects/traffic_rl_project
git status --short                                     # expected: no output
git fetch origin
git log --oneline origin/verification..verification     # expected: no output (no unpushed commits)
git branch -vv | grep -E "ahead|gone"                  # expected: no output
git push origin --tags                                 # push the tags too (v0-findings, v1-verified, ...)
```

Save another copy of the report PDF, the slides and the submission zip in `~/Documents` or cloud storage. Done when: none of the 4 commands above prints anything unexpected.

- [ ] **E13.2 Measure the usage first** (paste the output into the log in "Overview", to compare with E13.7)

```bash
df -h ~ | tail -1                                       # note Avail
du -sh .venv verification/esbmc/build .hypothesis 2>/dev/null
du -sh "$(brew --cellar)"/* 2>/dev/null | sort -h | tail -12   # the 12 largest Homebrew packages
brew deps esbmc                                         # the dependencies esbmc brought in
du -sh "$(brew --cache)" ~/Library/Caches/pip 2>/dev/null
```

- [ ] **E13.3 Delete the generated files in the repo** (the venv holds SUMO, the largest part)

```bash
cd ~/projects/traffic_rl_project
deactivate 2>/dev/null
rm -rf .venv verification/esbmc/build .hypothesis .pytest_cache .mypy_cache
find . -name __pycache__ -type d -prune -exec rm -rf {} +
rm -rf /tmp/esbmc-hello                                 # the hello test of E2.2
```

- [ ] **E13.4 Uninstall ESBMC and its dependencies**

```bash
brew uninstall esbmc
brew autoremove --dry-run     # first see what would be removed (llvm, boost, bitwuzla, z3, ...)
brew autoremove               # removes only packages installed as dependencies that nothing uses now; packages you installed yourself are kept
brew cleanup --prune=all      # removes download caches and old versions
which esbmc                   # expected: esbmc not found
```

- [ ] **E13.5 Only if an E2.3 fallback was used**

| Fallback used | What to delete |
| --- | --- |
| B release package | The unzipped directory and `esbmc-macos.zip`; the `export PATH=...` line added to `~/.zshrc` |
| C build from source | `rm -rf ~/tools/esbmc-src` (including the build output); use `brew leaves` to find the packages installed for the build, and `brew uninstall` them once you are sure that no other project needs them |
| D OrbStack | `orb list` shows the Linux machines you created; `orb delete <name>`; then `brew uninstall --zap --cask orbstack` (`--zap` also deletes the app data) |

- [ ] **E13.6 Optional: the Claude Code plugin, Python, gh, the whole repo**

If you did E1.5, enter in Claude Code:

```text
/plugin uninstall esbmc-plugin@esbmc-marketplace
/plugin marketplace remove esbmc-marketplace
```

Delete the rest only if no other project uses it:

```bash
rm -rf ~/Library/Caches/pip               # pip download cache
gh auth logout
brew uninstall gh python@3.12             # if another package still depends on them, brew refuses and says which one
brew autoremove && brew cleanup --prune=all
rm -rf ~/projects/traffic_rl_project      # only after all of E13.1 passes; git clone again if it is needed later
```

Keeping the Xcode Command Line Tools and Homebrew itself is recommended: other development tools rely on them, and removing them removes git as well.

- [ ] **E13.7 Measure again**

```bash
df -h ~ | tail -1                                         # compared with Avail in E13.2, the difference is the space freed
brew list --formula | grep -iE "esbmc|bitwuzla|z3|boost|llvm"   # expected: no output, unless another project uses them
```

Done when: `which esbmc` finds nothing, and the extra Avail space compared with E13.2 is recorded in the log.
