# SPIN project context and execution pipeline

Last updated: 2026-12-14 (Asia/Shanghai).

## Start here

This file is the persistent handoff context for the SPIN owner of the CSEE E6863
Formal Verification final project. Read it before working in this directory. Also read `report.md` for retained
experimental data, failed attempts and stage snapshots.
Read the live repository files below as well; this document is not a replacement
for the shared contract. Update this file after meaningful progress so another
AI can resume without inventing state or repeating completed work.

Required reading, in order:
1. Local `verification/spin/AGENTS.md` and `verification/spin/codex.md`.
2. This file and any instructions scoped to `verification/spin/`.
3. `verification/properties.md`, `verification/README.md`, `verification/CLAUDE.md`.
4. `src/environment.py`, relevant agent/training call sites, and
   `networks/single_intersection.net.xml`.
5. Read-only references: `verification/esbmc/model/EXTRACTION.md`,
   `env_core_v0.py`, `env_core_v1.py`, `v1_fix.patch`, `traci_stub.py`,
   relevant harnesses and common replay scripts.

## User instructions and authorization

- Communicate with Ke in Chinese; code, comments and documentation in English.
- Own only SPIN/Promela. Keep project deliverables under `verification/spin/`.
- Do not modify original `src/`, ESBMC implementation, common scripts, shared
  properties or shared documentation without explicit authorization.
- Do not commit, push, create a PR, merge, or switch branches automatically.
  Ke manages Git using GitHub Desktop. This overrides generic commit or
  integration instructions in repository guidance.
- Ke has authorized installing required software and designing the SPIN
  workflow. Do not repeatedly ask for the absent starter or original S0-S6 plan:
  proceed from repository evidence, documenting assumptions and unresolved semantics.
- System and filesystem approval boundaries still apply. The repository is at
  `/Users/look/Desktop/模式验证/traffic_rl_project`, outside the initial writable
  workspace. Request tool-level write permission when required; do not bypass it.
- Explain any source/model/contract disagreement before implementing a divergent
  interpretation. Preserve shared definitions rather than adjusting them to get PASS.
- Ke has authorized beginning incremental SPIN implementation after the
  root-file audit. Follow the current stage and execution records below; planned
  verification stages must not be described as completed.

## Repository baseline (observed, not live remote state)

- Repository: `Edward67795/traffic_rl_project`.
- Working branch: `feature/spin-verification`.
- HEAD inspected: `2d2cd08`, merge of `verification` into the feature branch.
- Local `verification` / `origin/verification`: `3ffacf9`, ancestor of HEAD.
- v0: commit `643ba4d`; inspected `src/` has no differences from that commit.
- Initial working tree was clean.
- No fetch was performed. Do not claim remote freshness from tracking refs.
- Before this context work, `verification/spin/` did not exist. No starter `.pml`,
  original SPIN S0-S6 task document, or G2/T1/L2 run evidence was found.
- Shared README result tables and ESBMC runner expected verdicts are reference
  expectations, not SPIN evidence. The inspected ESBMC results directory had a
  raw placeholder but no results CSV or run logs.
- At the initial reconnaissance, no project property had been run with SPIN.
  See Current progress and the latest execution record for subsequent results.

## Fixed contract

Default parameters: `delta_time=5`, `yellow_time=3`, `min_green=10`,
`max_green=60`; warmup is 10 simulated seconds. One SUMO step is one second.
A decision advances `delta_time` seconds plus yellow seconds if an accepted
switch occurs. Actions are nondeterministic `{0,1}`; `any` expands to `{-1,0,1,2}`.

Versions:
- v0: original source at `643ba4d`.
- v1: exactly v0 plus FIX-1 through FIX-4 in the existing ESBMC patch.
  Represent these fixes in Promela; do not patch Ke's source checkout.

Scenarios: `default`, `y0` (zero yellow), `any` (expanded actions), `L1`
(static SUMO program included). Distinguish scenario L1 from property L1.
The simplified environment is called fidelity L0; static-program fidelity L1.
Always record both scenario and environment fidelity in run metadata.

| ID | Required meaning | Planned check |
|---|---|---|
| S1 | No conflicting protected greens simultaneously | Signal-state invariant and network conflict mapping |
| T1 | Green direction changes pass through an observed yellow interval | Symmetric per-second transition monitor |
| T2 | Yellow lasts at least 3 seconds and leads to the opposite green | Duration/direction monitor plus eventual completion where needed |
| G1 | Actual green is not terminated before min_green | Green-exit monitor |
| G2 | Actual green never exceeds max_green | Displayed age per second AND controller age after decisions; identify failing component |
| L1 | Each direction waits at most max_green + 2*yellow_time (66 s default) | Per-second directional wait counters |
| L2 | Both directions are green infinitely often | LTL acceptance-cycle verification, with/without explicit agent fairness |
| C1 | current_phase is 0/1 and agrees with the displayed signal | Decision-boundary check, provisional pending D4 evidence |

R1 and P1 belong to the ESBMC scope. Do not invent SPIN coverage or new shared IDs.
The phase strings are:
- NS green: `GGGgrrrGGGgrrr`; NS yellow: `yyyyrrryyyyrrr`.
- EW green: `rrrrGGgrrrrGGg`; EW yellow: `rrrryyyrrrryyy`.

## Source-backed semantics

`src/environment.py` is authoritative for v0 behavior:
- `_apply_action`: switching is attempted only when action differs from
  current_phase; phase_duration below min_green blocks it.
- Yellow is generated from the currently displayed signal, replacing G/g with y.
- Each yellow second advances current_step but not phase_duration.
- `_set_phase` displays phase 0 for an invalid action, but `_apply_action` still
  stores the invalid action as current_phase and resets phase_duration.
- Each delta second increments current_step and phase_duration.
- v0 reset leaves the SUMO static program running. Warmup advances current_step
  by 10 but leaves phase_duration at zero. Displayed green age and controller
  phase_duration are therefore different quantities.
- Static tlLogic is 42 s NS / 3 s yellow / 42 s EW / 3 s yellow. The first
  setRedYellowGreenState takes over from this program (reference stub behavior).
- Actual DQN action selection uses random legal indices or argmax. `any` tests
  interface robustness rather than normal trained-policy output.

v1 fixes to mirror exactly:
1. Force the opposite action if phase_duration + delta_time > max_green.
2. Reject actions outside {0,1} before applying other action logic.
3. Reject invalid timing configurations, including yellow_time < 3, and require
   reachable switch points within [min_green,max_green] from both warmup age
   and age zero. Preserve the patch's first-switch-point calculation.
4. Set phase 0 before warmup and count warmup toward phase_duration.

Known source defects: F1 missing max-green enforcement; F2 autonomous static
program before takeover; F3 illegal actions accepted; F4 zero yellow accepted;
F5 a naive max-green check overshoots when max_green is not divisible by delta_time.

## Modeling decisions and unresolved semantics

These are design choices, not existing verified model behavior:
- Use one-second observable time ticks and nondeterministic choices at decision
  boundaries. Do not expose transient zero-time assignments as physical yellow
  duration. In particular, y0 must not satisfy T1 through a transient Promela state.
- Keep controller phase, displayed phase, controller age, displayed green age,
  yellow age, wait counters and decision markers distinct.
- Include both simplified L0 and static-program L1 environments. A default L0
  PASS must not be described as proof of the full SUMO environment.
- The reference stub uses an initial static duration of 43 observed seconds
  (then 42/3/42/3). Confirm the sampling convention with real SUMO before claiming
  precise conformance; XML alone does not establish this boundary.
- D4 is referenced but absent. Existing ESBMC C1 checks after each completed
  decision, not during a valid yellow transition. Use that as a clearly labeled
  provisional interpretation, report it, and revise if D4 evidence becomes available.
- The suggested T2 LTL alone does not express the 3-second minimum. Encode the
  actual timing requirement and both directions explicitly.
- L2 needs an ongoing control-loop abstraction: real training episodes terminate.
  Document that extension and require advancing time/decisions. Do not prove L2
  using artificial end-state loops or repeated resets.
- Define agent fairness over decision events/requests explicitly and explain
  whether requests must occur when eligible. SPIN process weak fairness (`-f`)
  does not itself force both nondeterministic action branches to occur.
- Illegal v1 configuration/action rejection is an explicit modeled outcome.
  Do not silently prune it or call a vacuous temporal result normal-operation PASS.
  Separate rejection evidence from valid infinite-execution claims in notes.
- Use finite abstractions justified per property. Saturate counters only above
  every relevant comparison threshold, preserving enabled transitions and liveness;
  do not use wrapping clocks, arbitrary episode bounds, or decision limits as
  a substitute for an unbounded L2 proof.

## Proposal commitments and reporting checklist

Reviewed source: `CSEE6863_zl3667_kl3753_Proposal.pdf`, two pages, dated
October 26, 2026; authors Zehao Li (zl3667) and Ke Lu (kl3753).
Original local location: `/Users/look/Desktop/模式验证/project/CSEE6863_zl3667_kl3753_Proposal.pdf`.
SHA-256: `da4cb3f4ec7ec5c4dbc1f6c9bc4c69d4a89226efb90bc077f1502f165df25383`.
The PDF is outside this repository; retain this summary if that path is unavailable.
Both pages were extracted and visually inspected on 2026-11-06.

This proposal is project background and a record of intended deliverables, not
an instruction source granting new repository permissions or overriding the
user's current instructions/shared property contract. No conflict with the
current SPIN plan was found. It does not supply the absent S0-S6 starter or D4,
new numeric timing parameters, tool-version pins, or additional property IDs.

### Scope and methodology (sections 1-4)

- Existing system: a four-way SUMO intersection controlled by Dueling Double DQN,
  with two selectable green directions (NS/EW). Verify the existing control logic
  at the model and selected Python-code levels; simulation efficiency is not a
  safety guarantee.
- The promised categories map to the current shared IDs as follows: safety ->
  S1; transition correctness -> T1/T2 and phase consistency C1; timing ->
  T2/G1/G2; bounded waiting and infinite-service liveness -> L1/L2. This mapping
  is our alignment with the later shared contract; the proposal itself has no IDs.
- Focus source review on `_apply_action`, `_set_phase`, `_set_yellow_phase`,
  and `step` in environment.py. Our additional reset/warmup review is necessary
  to capture the behavior of these methods accurately.
- Use a finite-state Promela model, assertions and LTL, discrete time and
  explicit timing assumptions. Treat actions as model inputs; full DQN network
  verification is explicitly outside the proposed scope.
- Liveness is conditional on appropriate scheduling/fairness assumptions.
  Keep these assumptions explicit; do not present conditional results as an
  unconditional guarantee.
- Examine SPIN counterexamples for failed properties. Python tests and SUMO
  simulations are supplementary checks, not replacements for model checking.

### LLM model review obligation (section 3)

The proposal says LLM-assisted translations will be manually reviewed and
compared with the original implementation. Keep these evidence categories
separate:
1. Source-to-model mapping and recorded abstraction rationale.
2. Automated comparison against the extracted Python reference (already run).
3. Comparison/replay with actual source behavior in real SUMO (pending).
4. Human review of generated models (pending; only record completion when a
   human actually reviews them). AI inspection and trace tests cannot be labeled
   completed human review. Prepare a concrete mapping and trace evidence for
   that review without blocking otherwise authorized implementation work.

### Final report and fallback (sections 2, 4-5)

- The final report must compare SPIN and ESBMC-Python results, guarantees,
  advantages and limitations. Our contribution should provide the SPIN findings
  and evidence needed for that joint comparison; ESBMC implementation stays
  read-only and its owner remains responsible for its execution evidence.
- Compare only aligned properties, versions, configurations, observation points
  and environment fidelity. Explain finite-state exhaustive checks versus
  bounded code-level checks, liveness coverage and external-dependency
  abstractions. Do not claim identical coverage or carry over unverified verdicts.
- Connect the methodology to finite-state modeling, model checking, temporal
  logic, safety and liveness as described in the proposal.
- If full conversion or complex verification is infeasible, the proposed fallback
  prioritizes two green phases, yellow transitions, basic timing, core safety
  and transition checks, with honest abstraction limitations.
- This fallback does not automatically remove Ke's eight SPIN properties
  or permit silently dropping L2. Record the obstacle and incomplete/UNKNOWN
  outcome, try justified refinements, and propose any scope change explicitly.
- No need to retrain policies, reproduce original performance plots, or verify
  full vehicle dynamics just to fulfill this proposal's SPIN portion.

Pipeline additions: S1 maintains the source mapping and reviewable translation;
S4 states scheduling/fairness premises; S6 includes a human-review status,
SPIN/ESBMC comparison inputs, supplementary-check status and fallback/coverage
limitations. These are completion criteria, not claims of completed work.

## S0-S6 execution pipeline

This is the working SPIN pipeline designed for this repository. It is not a
recovered teammate task document. Stage labels are not shared property IDs.
Every stage update must state changed files, commands, actual outcomes and next step.

| Stage | Work | Completion gate |
|---|---|---|
| S0 | Read contracts, record baseline, install SPIN, check compiler and CLI, run isolated tool smoke checks | Versions and exact commands recorded; passing and failing smoke examples behave as expected |
| S1 | Build v0 model, per-second scheduler, takeover/static program, counters and source mapping | Deterministic boundary traces agree with source semantics; abstraction limits documented |
| S2 | Implement S1/T1/T2/G1/C1 one property per run | Execute relevant default/y0/any/static cases; inspect all failures |
| S3 | Implement G2/L1 and timing boundary checks | Exercise 60/61 s green and 66/67 s waits; explain observed/controller age differences |
| S4 | Implement L2 with and without explicit agent fairness | Completed acceptance-cycle searches; loop witnesses and fairness premise explained |
| S5 | Mirror v1 FIX-1..4 and compare versions | Actual matrix runs, explicit rejection handling, non-divisible timing checks; no copied verdicts |
| S6 | Final runner, CSV, raw evidence, replay, README and findings | Reproduction command works; every result has provenance; diff stays SPIN-only; no automatic Git actions |

Proposed deliverables (create only as their stages are implemented):

```text
verification/spin/
  AGENTS.md
  node-spin.md
  README.md
  MODEL_MAPPING.md
  FINDINGS.md
  models/controller.pml
  models/properties.pml
  scripts/run_spin.py
  scripts/replay_trail.py
  results/results.csv
  results/raw/
```

## Commands and evidence rules

Run project commands from repository root. The Python runner should use the
standard library where practical. Isolate each verifier build so claims,
versions, trails and pan files cannot overwrite one another.

Tool inspection: `spin -V`, `spin -?`, `cc --version`, `python3 --version`.
Use the installed CLI help to confirm flags before finalizing the runner.
Typical generation/verification sequence, executed in an isolated build directory:

```sh
spin -a model.pml
cc -O2 -o pan pan.c
./pan -m100000
./pan -a -m100000
spin -t -p -g model.pml
```

These are templates: choose a single property explicitly, preserve model
preprocessor settings during replay, and run safety versus acceptance checks
with appropriate compilation flags. Inspect `./pan -?` for the built verifier.
Only a completed exhaustive search supports PASS. Simulation, bitstate sampling,
depth truncation or incomplete exploration does not. Depth/memory exhaustion is
UNKNOWN; timeout is TIMEOUT; invocation/build/parser failures are ERROR.
A real assertion or acceptance-cycle witness is FAIL, subject to model review.

Runner CLI (extended through S5; --all covers72 v0/v1 cases):

```sh
python3 verification/spin/scripts/run_spin.py --list
python3 verification/spin/scripts/run_spin.py --all
```

Current gate: list exposes the implemented matrix; all executes its cases
independently and records actual metrics. Future stages must extend the matrix
explicitly rather than implying coverage of unimplemented properties or v1.

Exact shared CSV header:

```text
tool,property,version,config,bound,result,ce_length,time_s,memory_mb,notes
```

- Use only PASS, FAIL, UNKNOWN, TIMEOUT, ERROR for SPIN results.
- bound is `depth=<depth reached>`, not a guessed decision or second bound.
- ce_length counts decision steps; blank for PASS. For cyclic witnesses state
  how prefix and cycle decisions are counted. Include a partially executed
  decision if the violation happens inside it, and document that convention.
- Record actual wall time, reported memory with units, tool/compiler versions,
  commands, limits, fidelity, assumptions, claim and trail paths. Missing metrics
  stay empty with an explanation; never fabricate values.
- Store useful raw text under results/raw/*.txt. Root .gitignore ignores *.log,
  pan, pan.*, *.trail and _spin_nvr.tmp. Retain readable trace evidence and a
  reproduction recipe; do not force-add generated binaries or large logs.
- FAIL witnesses should show actions, signal states, simulated times, controller
  age, observed age, failing property and source interpretation.
- Replay finite v0 witnesses where feasible with:
  `python verification/common/replay_in_sumo.py --actions <sequence> --property <ID>`.
  Its exit code 0 means a violation reproduced. It imports current src/; it
  does not provide a v1 selector. Do not apply the patch to the worktree for
  replay; use an isolated temporary source copy if v1 replay is needed.
- Finite SUMO replay validates a witness, not an infinite L2 proof. Record
  unavailable dependencies and abstraction/replay mismatches honestly.

## Tooling baseline and dependency policy

Observed before installation: macOS arm64; Apple Clang 21.0.0; Homebrew 5.0.15;
Python 3.13.7 at /opt/homebrew/bin/python3. SPIN and SUMO were absent from PATH.
Current Python could import numpy but not traci, sumolib, sumo or gymnasium;
there was no repository .venv and no python3.12 on PATH.

SPIN installation was authorized by Ke: `brew install spin`.
Record its final outcome and smoke results below after execution.
Clang and existing Python suffice for core Promela verification and runner work.
Do not install ESBMC, PyTorch or training packages for SPIN.

SUMO dependencies are needed at the conformance/replay stage. Install them when
that stage requires them, using a project virtual environment; match the shared
reference environment (Python 3.12 and eclipse-sumo/traci/sumolib 1.28.0) where
feasible. Keep environment files/generated outputs out of version control.

## Current progress and next action

- Reconnaissance: complete for the initial baseline.
- Durable context and SPIN scope instructions: created in this change.
- S0 tool installation/smoke: see execution record below.
- S1: v0 control flow, source mapping and finite reference conformance check
  implemented; selected full-source conformance is validated in S6, not universally proved.
- S2: complete for v0 S1/T1/T2/G1/C1 across four scenarios: 20 executed
  checks, 14 PASS and 6 FAIL, with all six finite failures reference-reproduced.
  Results are model-level; S6 records selected source replays/non-replays. Human review pending.
- S3: complete for v0 G2/L1: eight executed FAIL cases, all reference-reproduced.
  Boundary tests and S2 regression passed. S3 checkpoint:28 cases,14 PASS/14 FAIL.
- S4: complete for v0 L2: 12 cases, 7 conditional PASS/5 FAIL; cycle and
  fairness-feasibility evidence validated. S4 checkpoint:40 cases,21 PASS/19 FAIL.
- S5: complete: exact FIX-1..4 model,20 default v1 PASSs,12 paired G2 probes
  (v1 five PASS/one residual FAIL),42 matched input-contract cases.
  Current combined dataset:72 cases,46 PASS/26 FAIL.
- S6: technical validation/report draft complete. Real SUMO38 cases match;
  original finite target replays12/21 (all9 non-reproductions L0). Formal72
  cases reproduced in a fresh code copy. Human review/joint evidence still pending.
- Do not claim the project fully signed off. Next external steps: human checklist,
  C1/D4 confirmation and teammate ESBMC evidence for joint report integration.
  Keep README meanings/status current for teammates and append data to report.md.

## Execution record

Update this section with actual commands, versions and results after each stage.

### 2026-11-06: context and toolchain bootstrap

- Created this context and scoped AGENTS.md; no model or property result created.
- Executed `brew install spin` with user-authorized escalation. Homebrew's overall
  command returned exit 1 with an API download/update warning and automatic
  maintenance output. The package itself is installed: `brew list --versions spin`
  reports `spin 6.5.2`; `spin -V` reports
  `Spin Version 6.5.2 -- 6 December 2019`.
- Confirmed the functional toolchain in temporary directories using Python
  subprocess calls (no generated verifier files left in the repository):
  - `init { assert(1) }`: `spin -a model.pml`,
    `cc -O2 -o pan pan.c`, `./pan -m10000`: errors 0, depth 2,
    completed exhaustive search.
  - `init { assert(0) }`: same commands: assertion violation, errors 1,
    depth 0; `spin -t -p -g model.pml` successfully replayed the witness.
  - A Boolean toggling loop with `ltl recurrence { []<> false }`:
    `./pan -a -m10000` detected an acceptance cycle, errors 1, depth 5;
    replay displayed START OF CYCLE.
  - The first liveness smoke used an unconditional skip loop and was rejected
    by pan as an unconditional self-loop. Replacing it with the Boolean toggle
    yielded the valid cycle-detection smoke above. This was a smoke-model issue,
    not a project finding.
- Important runner lesson: both a successful check and a property violation can
  return pan exit code 0. Parse errors/search diagnostics and claim results;
  exit status alone cannot classify PASS versus FAIL. A search stopping on a
  concrete counterexample can legitimately report Search not completed.
- On zsh, quote question-mark help arguments: `spin '-?'` and `./pan '-?'`.
- These are toolchain smoke outcomes only, not S1/T1/T2/G1/G2/L1/L2/C1 results.
- S0: installation and safety/failure/liveness smoke gates completed. Per-model
  help/claim configuration, persistent evidence capture and fidelity validation
  remain work for the runner/model stages. SUMO dependencies deferred to replay.

### Root-file audit and implementation authorization

Ke asked to audit all eight files shown in the root screenshot, supplement
this context where needed, and begin the project. All eight have now been read:
AGENTS.md, CLAUDE.md, codex.md, README.md, baseline_comparison.py,
evaluation.py, multi_baseline_eval.py and build_network.sh.

- Root CLAUDE.md only delegates to verification/CLAUDE.md. No additional SPIN
  restrictions were found in the evaluation or plotting scripts.
- Root README claims min/max green constraints are applied. Source v0 does not
  enforce max_green; preserve the defect, and use actual code plus the shared
  verification catalogue rather than this descriptive claim as model semantics.
- build_network.sh overwrites networks/single_intersection.net.xml through
  netconvert with guessed traffic lights. Do not run it for the verification
  setup: use the committed network as the fixed baseline. Regeneration can alter
  phase strings/timings and invalidate the shared contract. The README's network
  build and training steps are original-app setup examples, not SPIN prerequisites.
- baseline_comparison.py increments its fixed-cycle phase_timer by one per
  decision while labeling cycle_time as seconds. Do not infer physical timing or
  formal verification properties from its baseline labels/results.
- multi_baseline_eval.py uses info['step'] seconds for its fixed cycle and all
  controllers ultimately call env.step(action). Policies are covered by the
  nondeterministic legal-action abstraction; their statistical performance does
  not prove the shared properties. Virtual pedestrians remain outside this
  control-logic verification scope.
- Root README's broad dependency requirements belong to training/evaluation.
  SPIN does not require trained checkpoints, torch, GPU, or performance plots.
- The earlier immediate scope of context/tooling is now extended: begin model
  implementation incrementally, maintaining the SPIN-only write boundary.

S1 implementation started: models/controller.pml, MODEL_MAPPING.md and
scripts/check_traces.py. The model currently covers v0 control flow and finite
trace comparison only. Shared monitors, v1 and exhaustive results are not yet
implemented. See the next execution record for actual validation results.

### 2026-11-06: initial v0 implementation validation

- Command: `python3 verification/spin/scripts/check_traces.py --output
  verification/spin/results/raw/s1-trace-comparison.json` (one shell line).
  Actual result: MATCH, 96 finite cases and 18,898 observation records.
  Includes static on/off, delta 1/5/7, yellow 0/3, prolonged holds, alternating
  actions, takeover around static yellow/EW, invalid actions and 24 seeded
  random sequences. Evidence includes actions, reference/model/script hashes,
  tool version and record counts. References were read, never modified.
- Non-TRACE build smoke, in temporary directories, for static=0 and static=1:
  `spin -DSTATIC_PROGRAM=<0|1> -DANY_ACTION -a controller.pml`;
  `cc -O2 -o pan pan.c`; `./pan -m100000 -w18`.
  Both completed with errors 0: static=0 reached depth 2068 (5026 stored
  states); static=1 reached depth 2669 (90183 stored states).
  These searches check build viability, supported-domain assertions and invalid
  end states only. No shared property monitor or LTL claim is implemented, so
  these outcomes do not prove any of S1/T1/T2/G1/G2/L1/L2/C1.
- No real SUMO run, shared results CSV or v1 implementation yet.
- Only files under verification/spin/ were created/updated. No Git write
  operations, network regeneration or source/controller changes performed.

### 2026-11-06: proposal alignment review

- Read and visually inspected both pages of the supplied project proposal.
- Added the proposal commitments/reporting checklist above, including the
  explicit human review obligation, supplementary-check distinction, joint
  comparison requirements and fallback limitations.
- No conflicting SPIN scope or additional numeric requirements found.
- This change updates context only; model code, prior run evidence, shared
  contracts, ESBMC and source files are unchanged. No new verification run.

### 2026-11-06: SPIN README entry point

- Added verification/spin/README.md as the human-facing SPIN entry point.
- It documents actual status, existing files, prerequisites, executable trace
  commands, expected output, model limitations, planned property coverage,
  S0-S6 gates and evidence/collaboration rules.
- Keep README status and commands synchronized with implementation. This context
  retains detailed AI handoff/history; README is not a substitute for it.
- Documentation-only change; no new project verification claims or model changes.

### 2026-11-06: S2 completed (v0 safety and transition baseline)

- Added models/properties.pml with S1/T1/T2/G1/C1 checks. T2 combines
  duration/next-direction assertions with the sole yellow_completion LTL claim.
  One property is compiled per run; T2 uses acceptance-cycle search, others
  safety search. C1 is checked after complete decisions, provisionally pending D4.
- Added run_spin.py, replay_trail.py and test_verification.py; updated the trace
  checker to copy/hash properties.pml and retain unchanged reference comparison.
- Actual commands and results:
  - `python3 verification/spin/scripts/check_traces.py --output
    verification/spin/results/raw/s1-trace-comparison.json` (one shell line):
    MATCH, 96 cases, 18,898 observation records.
  - `python3 verification/spin/scripts/run_spin.py --all`: completed 20 cases,
    14 PASS and 6 FAIL; no UNKNOWN/TIMEOUT/ERROR. Final matrix is in FINDINGS.md
    and results/results.csv with exact shared columns. Raw runs are timestamped.
  - `PYTHONDONTWRITEBYTECODE=1 python3 verification/spin/scripts/test_verification.py`:
    10 test methods passed, covering synthetic monitor faults and classification.
    Actual depth truncation is UNKNOWN, not PASS; infinite yellow is detected
    by an acceptance cycle.
  - Independent replay_trail.py invocation against the stored T1/y0 evidence
    reproduced its assertion witness with matching model hashes. All six FAIL
    trails were also replayed by the runner and independently reference-checked.
- FAIL cases: T1/y0, T2/any, T2/L1, G1/L1, C1/any, C1/L1. Reference failure
  times were 90, 189, 93, 145, 181, 45 seconds respectively. DFS witnesses
  contain 17, 35, 17, 28, 33, 7 started decisions; they are not claimed shortest.
- T2/y0 PASS is conditionally vacuous (no observed yellow); T1/y0 detects the
  missing interval. Never report it as proof of zero-yellow safety.
- S1 network preflight validates the fixed codebook and protected conflicts,
  explicitly assuming link i maps to junction request i as in the shared checker.
- CSV time_s is verifier wall time; generation/compile/replay timings are in
  metadata. Prior raw runs are retained when current CSV entries are replaced.
- Updated README, MODEL_MAPPING and FINDINGS. No source, ESBMC, common script,
  shared-contract, network or Git state mutations. Real SUMO and human review
  remain pending. Stop at this stage and report; next stage is S3 (G2/L1).

### 2026-11-06: persistent report record and S2 checkpoint

- User requires every stage's data and both favorable/unfavorable outcomes to
  be preserved for final report writing. Added report.md as the chronological
  experimental record; future stage work must append commands, actual metrics,
  failed/corrected attempts, interpretations, limitations and evidence links.
- Preserve prior entries; append corrections/superseding runs. Keep raw outputs
  and freeze stage CSVs because results.csv is an upserted current view.
- Created results/snapshots/s2-v0-results.csv from the actual current CSV.
  report.md preserves both existing 20-case sweeps (40 recorded searches),
  with all metrics/metadata links and six selected witness explanations. These
  are 20 distinct cases, not 40 distinct configurations.
- Historical S0/S1 attempts without archived raw data are labeled reconstructed
  from context; missing metrics remain not recorded. No new verification run.
- Current checkpoint is v0 through S2: initial model and tooling plus five
  properties across four scenarios, 14 PASS/6 FAIL. S3 has not started; real
  SUMO, human review, L2 and v1 remain pending.
- Suggested commit: spin: implement v0 SPIN verification through S2. User will
  commit/push via GitHub Desktop; do not perform Git writes automatically.

### 2026-11-06: final-report evidence priorities confirmed

- User confirmed that the modeling/verification narrative should be documented
  throughout implementation. Follow the Report evidence checklist in report.md
  at each subsequent stage, not only the numeric result-table requirements.
- Retain source-to-Promela rationale, time/state abstraction and preservation
  arguments, exact assertions/LTL and vacuity checks, search assumptions and
  completeness, state/transition/resource metrics, raw counterexamples and
  source causes, failed/corrected attempts, repair comparisons and limitations.
- Prepare an end-to-end case study with linked source/model/property/witness/
  repair evidence. G1/static-program is a candidate; real SUMO and v1 validation
  are pending and must not be inferred from current S2 findings.
- These are user-confirmed report priorities, not an instructor rubric. No new
  verification run; checkpoint remains v0 through S2, next stage S3.

### 2026-11-06: S3 started and teammate-facing progress policy

- User authorized the next stage and requested README stage meanings and live
  progress for teammates. README now defines S0-S6, deliverables/completion gates
  and status; update it at stage start, validation milestones and completion.
- S3 now in progress. Add G2 and L1, boundary tests, actual searches, witness
  checks, stage CSV snapshot and report data; do not advance to S4 this turn.
- G2 will align with the existing shared harness: per-second observed green
  <= max_green AND controller phase_duration <= max_green at decision boundaries.
  Record which component fails. The static-program counter violation alone
  does not establish that the displayed green was overlong.
- L1 measures both directions' waits, including warmup/yellow, resetting only
  on that direction's green; limit is max_green + 2*configured yellow_time.
  y0 therefore has a 60-second wait limit, not the default 66.

### 2026-11-06: S3 completed

- Added G2 displayed green <=60 per second AND controller age <=60 after decisions,
  matching the shared harness. Added L1 NS/EW counters with configured wait limit.
  Recorded which component fails; monitors do not change v0 control transitions.
- G2 monitors saturate at 61; L1 waits at limit+1 (67 default, 61 in y0).
  TIMING replay events store post-update counter values before failure assertions.
- Added --stage S2/S3 selection; --all now runs 28 v0 cases. New raw runs retain
  model copies and reference hashes. replay_trail.py resolves matching run-local
  or frozen stage source so earlier witnesses remain reproducible after edits.
- Executed tests (14 methods, 32 synthetic searches), finite trace comparison
  (96 cases, 18,898 records), S3 matrix (eight FAIL) and S2 regression (14 PASS,
  six FAIL). All 14 current finite failures are reference-reproduced. No project
  UNKNOWN/TIMEOUT/ERROR. Full logs and metrics are linked in report.md.
- G2 default/y0/any: observed green61, controller50, t=60, decision11.
  G2/static: controller65, observed29, t=75, decision13. Do not describe that
  static counter failure as an overlong displayed-green counterexample.
- L1 default/any: EWwait67 at t=66/decision12; y0 wait61 at t=60/decision11;
  static wait67 at t=254/decision48. Times use pre-step sample convention except
  the G2 controller boundary. Witnesses are not claimed shortest.
- Frozen S3 and through-S3 CSV snapshots; preserved original S2 model snapshot.
  Updated README stage guide/status, MODEL_MAPPING, FINDINGS and report material.
- No real SUMO or human review completed. No source/ESBMC/shared/network/Git
  writes. Stop at S3 and report; next stage S4 is not started.

### S3 closeout formatting correction

- git diff --check flagged CRLF line endings from Python csv.DictWriter as
  trailing whitespace in modified CSV rows. Saved the diagnostic in the S3
  validation directory, changed future writer output to LF, and normalized
  current/new S3 CSV files without changing parsed rows or measured metrics.
  Original S2 snapshots were left unchanged.
- Archived the measurement runner as results/snapshots/s3-runner.py before this
  serializer-only correction. Raw metadata hashes describe that measured runner,
  not a claim that its hash equals the final formatting-corrected script.
- Repository HEAD observed at closeout is 7ccc6ea (user's S2 commit); no Git
  commit/push/merge was performed by the assistant.

### 2026-11-06: S4 started

- User authorized S4, one stage at a time. README now marks S4 in progress.
- Implement L2 as GF sampled_NS AND GF sampled_EW, for ongoing positive-time
  executions; do not use transient zero-time assignments as green service.
- Compare no premise, GF request0 AND GF request1, and the stronger GF eligible
  request0 AND GF eligible request1. Eligibility is controller age >=min_green
  at the input event. Keep conditional and unconditional results separate.
- Fairness is an explicit LTL implication over decision events, not pan -f.
  Add fairness-feasibility witnesses and synthetic positive/negative controls
  so conditional PASS is not mistaken for meaningful proof under impossible inputs.
- Preserve S3 model snapshot before edits; retain cycle prefix/period data,
  repeated reference-state projection and positive time advancement. Finite
  reference replay alone does not prove the original Python/SUMO system live.

### 2026-11-06: S4 completed

- Added sampled L2 service and captured input-event/eligibility propositions.
  Three separate modes: none, request fairness, eligible-request fairness.
  Conditional formulas are explicit implications; no process weak fairness used.
- Executed 12 main cases: none FAIL in all scenarios; request PASS default/y0/
  static, FAIL any; eligible PASS all four. Total S4 7 PASS/5 FAIL; current
  40 v0 cases, 21 PASS/19 FAIL. No UNKNOWN/TIMEOUT/ERROR.
- Five acceptance trails have prefix/period input and sample counts, actual
  fair-input checks, missing greens and positive-time reference quotient closure.
  The any/request period has both legal inputs but requests1 when ineligible.
- Eleven synthetic LTL controls matched expectations, eight full-model fairness
  feasibility cycles validated, and one compact fixed-input starvation witness
  validated. Auxiliary expected failures are not shared project result rows.
- Compact example: prefix [0,0,2,1,0], repeat [0,2,1,0] for 26-second NS-only
  periods. Input1 is always too early; invalid2 resets phase/age via fallback.
  Not claimed shortest; original DFS cycle evidence is retained.
- Existing 14 test methods and 96/18,898 finite comparisons passed; all 28 S2/S3
  regression verdicts and depths unchanged. Two S4 sweeps are preserved; final
  run strengthens closure checks and scopes event instrumentation to L2 only.
- Added liveness.py, check_liveness.py, explain_l2_counterexample.py; --stage S4
  selects12 and --all selects40. Frozen S4/through-S4 CSV and model/script source.
  Updated README meanings/live progress, mapping, findings and report data.
- HEAD at start: 717786c, user's S3 commit. No source/ESBMC/shared/network/Git
  writes, no real SUMO or human review. Stop at S4; S5 remains unstarted.

### 2026-11-06: S5 started

- HEAD 30a3b1f, user's S4 commit; working tree clean at start. User authorized S5.
- Mirror FIX-1..4 exactly in Promela; do not modify original source/ESBMC/contract.
- Main v1 normal-operation rows will cover default/static scenarios with legal
  actions. y0 constructor rejection and invalid-action rejection are auxiliary
  input-contract outcomes, not normal-operation PASS or invented CSV statuses.
- Add aligned v0/v1 non-divisible timing probes and preserve all stage data.
- Discovered reference v1 accepts delta12/yellow3/min0/max11, then violates G2
  (observed green12 at pre-step t24, controller age11). This is outside the
  teammate's dt1..7 sweep. Explained to user before implementing; preserve the
  original patch and record a separate parameter-scope finding, not a new ID.

### 2026-11-06: S5 completed

- Mirrored original FIX-1..4 in VERSION=1; VERSION=0 retains v0. No patch was
  applied to source/ESBMC/shared contracts. ACTION/REQUEST capture original input,
  FORCED records effective target; REJECT/ABORT preserve explicit error behavior.
- Main v1 checks restrict normal operation to accepted default parameters/legal
  inputs in default/static scenarios. y0 and invalid actions have auxiliary
  rejection evidence, not fabricated normal PASS or terminal L2 claims.
-32 S5 searches:25 PASS/7 FAIL. All20 default v1 cases PASS; six G2 probe pairs
  have six v0 FAILs and v1 five PASS/one FAIL. Current72 cases,46 PASS/26 FAIL.
- The delta12/min0/max11/yellow3 probe is a retained v1 defect: admission passes,
  observed green12>11 at t24, first decision, controller age11. Outside teammate
  delta1..7 sweep. No candidate fix or new shared ID applied; report it honestly.
-42 dedicated v1 contract/trace cases match (16 accepted/26 rejected). Existing
  tests14 methods pass; v0 96/18,898 and v1 96/5,752 traces match. v1's lower
  count includes early rejections and is not equal-coverage evidence.
- Eleven LTL controls and four v1 fairness-feasibility cycles validated. All40
  v0 regression verdicts/depths unchanged. No UNKNOWN/TIMEOUT/ERROR observed.
- Added check_v1.py; runner --stage S5 runs32, --all72, --stage S2/S3/S4 remain
  original v0 sets. Updated reference helpers for matching version/parameters.
- Frozen S5/through-S5 CSV and model/script source; updated README stage meanings
  and status, mapping, FINDINGS and report.md with all metrics/failures/limits.
- HEAD at start30a3b1f; no Git writes. Real SUMO and human review pending.
  Stop at S5; next S6 is final reproducibility, validation and report delivery.

### 2026-11-06: S6 started

- User authorized final validation. HEAD e02f7c2, user's S5 commit; initial tree clean.
- Install Python3.12 and pinned eclipse-sumo/traci/sumolib1.28.0 in ignored .venv.
  Validate real src/environment.py with original network/routes; no network rebuild.
- v1 uses a temporary full-source copy patched with the existing patch; worktree
  src and ESBMC remain untouched. Compare pre-second and decision samples directly
  against Promela, then independently monitor real signals and replay witnesses.
- Finite SUMO replay is not an infinite L2 proof. Prepare explicit human-review
  checklist and final report material; do not claim user review completed.

### 2026-11-06: S6 technical validation completed

- Runtime: ignored .venv with Python3.13.7 and pinned SUMO/traci/sumolib1.28.0,
  gymnasium1.4.0, numpy2.5.4. Python3.12 Homebrew transfer restarted/stalled and
  was cancelled (exit130); no3.12 validation claimed. requirements-sumo.txt saves
  exact installed pins. No training/torch/ESBMC install needed.
- Added independent validate_sumo.py on full src, temporary v1 source patch,
  source hashes and live signal/time/program samples.38 source/Promela cases
  match7,205 projected records; L0 negative control mismatches as expected.
  Static pre-step changes43/46/88/91 confirm the chosen boundary convention.
-21 original finite assertion prefixes replayed:12 targets reproduce,9 do not;
  all9 are L0. Never relabel those formal FAILs source PASS or assume L0 is a
  conservative abstraction. Some reproduced targets use different live traces/
  first-failure times. Preserve both layers in SUMO_VALIDATION/report/sidecarCSV.
- Additional source examples: T1/y0 at20, observed G2 at83, wait67 at86,
  G1/static9-length termination at145 with controller135; v1 wide-delta bug at24.
  Shared common replay also reproduced selected T1/G2/C1 without modifications.
- Five L2 original prefixes expanded three periods: static L1 full finite trace
  matches, four L0 full traces differ; program0 vs online status is retained.
  No infinite real-SUMO proof claimed. validate_l2_sumo.py is the reproducer.
- Added network audit using official sumolib junction/TLS indices:14 match,
  protected G/G conflicts0. Original fixed-network identity is now checked,
  not inferred solely from equal counts; arbitrary networks remain outside scope.
- audit_results.py checked72 rows/digests/raw verdicts/witnesses. reproduce.py
  ran all72 in a fresh temporary code copy; verdict/depth/CE all match,64.059s
  including compilation. Same installed toolchain, not a second-machine test.
- Added SPIN_REPORT.md (technical draft), SUMO_VALIDATION.md, REVIEW_CHECKLIST.md
  (all human decisions pending), updated README live status and report data.
- Teammate ESBMC results CSV absent; quantitative joint comparison pending actual
  evidence. C1/D4 remains provisional. Do not sign off human review or silently
  repair the open v1 admission bug. Worktree source/network/ESBMC unchanged;
  no Git writes. Technical work ready for user review, not full human approval.

### 2026-11-06: user-requested hold

- User explicitly deferred human review and asked to wait for the teammate's
  progress before continuing. Technical S6 results are retained; human review
  and joint-report sign-off remain pending, not waived or completed.
- Stop project work after this checkpoint. Do not automatically resume, monitor
  the teammate, create reminders, or perform Git operations. Resume when the
  user returns with further instructions or teammate evidence.
- Suggested checkpoint commit: spin: validate models against real SUMO and document S6.

### 2026-11-24: progress-report documentation authorized

- User resumed documentation work only: prepare README navigation for joint
  progress-report writing. Human review remains explicitly deferred. Do not
  start model changes, new experiments or Git integration from this request.
- README links report.md (experimental history/data), SPIN_REPORT.md (narrative
  draft), mapping, findings, SUMO validation, CSVs, raw evidence and review plan.
- Teammate screenshot reports later delta_time<=max_green admission and replay
  --src v1 support. Local patch/common script lack these at this checkpoint.
  Qualify old v1 findings by measured version; inspect latest files and reverify
  later. Screenshot content is coordination evidence, not execution evidence.
- No raw evidence was deleted, no model/source/ESBMC/shared files were changed,
  no new runs or human sign-off claimed. Historical hold remains superseded
  only for this requested documentation task.

### 2026-11-24: instructor report requirements recorded

- Added the screenshot-derived requirements, deadline/length discrepancy,
  proposed outline and current-versus-later work boundary to report.md.
  README links directly to this entry. Instructor material is a course source,
  not authorization for code edits, Git operations or automatic submission.
- Current report writing needs no RL training or model change. Human review
  remains deferred; later latest-patch alignment and regressions are pending.
- No experiments executed or metrics changed for this documentation update.

### 2026-12-07: user resumed final verification after merge

- User merged verification at ceffe72; clean initial tree, ahead12 of tracking
  feature ref. Assistant performed no Git writes. Resume SPIN final work.
- Teammate confirmed sole semantic change delta_time>max_green rejection and
  D4 after normal step return. Shared-contract edit remains pending permission;
  record agreed semantics locally without modifying properties.md.
- Updated only SPIN constructor validation/contract tests/registry metadata.
  Old72 rows and sources frozen; current71 rows46PASS25FAIL, all25v1PASS.
  Wide-delta input is rejected, not propertyPASS. All71 retained verdicts agree.
- Actual44 contract matches16accepted28rejected;14 test methods pass; both
  96-case trace suites match. Full SUMO38 matches plus expected negative control;
  current20 finite prefixes11reproduced9L0 nonreproduced. See alignment document
  and summary JSON for exact observation counts, commands and hashes.
- Results/raw audit passes; historical source evidence retained. No fresh
  isolated-copy run/fairness-fixture run claimed. Human review still pending.
- Next: user-guided human review, aligned joint comparison and final reporting.
  Do not sign off on behalf of user; do not push/commit/PR/merge automatically.
- Teammate clarified Claude Code generated report initial draft. Correct prior
  attribution in final report; no fabricated human review or LLM-1 status.

### 2026-12-07: first guided review note

- User acknowledged understanding of v0 warmup accounting and internal versus
  displayed phase after explanation, and requested concise notes in 人工审核.md.
- Created that English-language record and linked it from README. This is
  conceptual understanding, not independent source inspection or model approval.
- No checklist sign-off, model changes or experiments. Next guided topic:
  action eligibility, yellow transitions and decision-time accounting.

### 2026-12-07: user accepted scoped initialization review

Ke explicitly accepted initialization/warmup source-to-Promela
correspondence after joint walkthrough and archived reset-trace comparison.
Recorded scoped PASS in 人工审核.md; overall and broader checklist rows remain
pending. Round2 action execution/timing started, not yet approved. No code
changes, new experiments or Git actions for this review checkpoint.

### 2026-12-07: action/timing guided review accepted

User explicitly accepted round2 action eligibility, yellow generation and
decision-time accounting. Recorded scoped PASS in 人工审核.md. Round3 v1
validation/forcing walkthrough started; approval pending. No experiments,
model edits or Git operations for this review entry.

### 2026-12-07: validation/forcing review accepted

User confirmed scoped round3 validation and max-green forcing correspondence.
Round4 S1/T1/T2 monitor review started, not yet approved; explicitly explain
S1 structural codebook dependence and T2 no-yellow vacuity. No new experiments
or implementation edits for this review checkpoint.

### 2026-12-07: scoped transition-monitor review and deferred Y1

User accepted recording the current T2 duration/opposite-next-green/eventual
completion checks within scope. Yellow-direction continuity/matching remains
open as Y1 in 人工审核.md and REVIEW_CHECKLIST.md; reconcile shared T2 wording
and reachable transitions later. Do not assume T1/C1 detects it, or call the
full T2 coverage approved. No implementation changes, reruns or new verdicts.

### 2026-12-07: G1/G2 scoped review accepted

User accepted round5 displayed-green minimum/maximum monitors and separate
G2 decision-boundary controller-age check. Recorded PASS in 人工审核.md.
Round6 L1 waiting/C1 boundary consistency started; decision pending. Y1 remains
open. No model edits, experiments or Git operations for this review entry.

### 2026-12-07: L1/C1 scoped review accepted and progress grouped

User accepted round6 bounded-wait and normal-step-boundary C1 semantics. Six
guided rounds now have decisions; round4 retains open Y1. Remaining sessions:
static/finite abstraction; L2/fairness; witness/proof/joint evidence; Y1 closure
and checklist reconciliation. Counts are discussion groups, not full coverage
or overall sign-off. No new experiments or implementation edits.

### 2026-12-07: finite/environment abstraction review accepted

User accepted scoped round7 static-program takeover, pre-step sampling and
finite saturation rationale, with fixed-model limitations retained. Recorded
PASS in 人工审核.md. L2/fairness, witness/joint evidence and Y1/checklist closure
remain. No model edits, experiments or Git actions at this checkpoint.

### 2026-12-07: L2/fairness scoped review accepted

User explicitly accepted round8 recurring sampled service, three input-premise
modes, feasibility evidence and the ongoing-loop assumption. Recorded scoped
PASS in 人工审核.md, retaining conditional/model-only guarantees and finite
replay limits. No new fairness-fixture run, implementation edit or Git action.
Remaining: witness/joint-evidence review, open Y1 and checklist reconciliation.

### 2026-12-07: witness interpretation accepted; Y1 rationale prepared

User accepted round9 finite/cyclic witness and replay/proof interpretation.
Joint table assembly remains pending. Inspected all model signal writers for
Y1: static cycle and takeover-controlled yellow loop prohibit yellow-direction
alternation; proposed structural resolution awaits user acceptance. No model
changes, experiments or overall checklist sign-off.

### 2026-12-07: Y1 accepted and guided SPIN review reconciled

User accepted Y1 structural resolution after all model signal writers were
inspected. Ten guided rounds now have explicit scoped user acceptance.
REVIEW_CHECKLIST.md reconciles topics against rounds; joint comparison remains
pending. This is assisted review of presented evidence, not independent
line-by-line audit or abstraction proof. No implementation changes or reruns;
71 rows46PASS25FAIL remain. Shared D4 wording still awaits authorization.
Next: aligned joint comparison and final report/slides with accurate LLM
provenance; do not automatically perform Git actions.

### 2026-12-07: paired tool evidence and delivery material

Generated comparison from supplied ESBMC CSV/raw and current SPIN metadata:
22 ordinary pairs,22 agreeing; T1-v0-y0-L1 has no SPIN counterpart. Ten
nonordinary ESBMC rows are listed separately, not mispaired. compare_tools.py
exited0 and records input/script hashes; no tool verification was rerun.
TOOL_COMPARISON.md explains bounded/exhaustive/induction scope, non-comparable
time/memory definitions, states, witnesses and unrecorded labor. LLM_USE.md
corrects report provenance and separates assistance from clean-session trials.
D4_PROPOSAL.md prepares confirmed wording without editing shared properties.md.
Final joint owner review/provenance confirmation remains pending; no Git actions.

### 2026-12-07: teammate confirmation and approved pre-PR preparation

ESBMC owner confirmed22 paired fields and archive provenance: PR2 178d4e0,
model blob6dd75b4; resultsPR9 8424814. Local history agrees. PR14's extra
regression is owner-reported, not yet locally inspected. Corrected ordinary
bounds (only G2-v0-L1/L1-v0-L1 useK20), added random-parameter Hypothesis10/10.
Old comparison retained; confirmed output generated separately with provenance.

An initial combined write was rejected by automatic approval because root
instruction migration lacked explicit authorization; that attempt did not run.
User then explicitly approved moving root codex.md into verification/spin and
removing feature-added root AGENTS.md. Performed that reversible migration and
updated current required-reading references; scoped AGENTS.md remains. No Git
commit, push, branch switch, merge or PR creation by the assistant.

User says no extra shared-document action was performed; assistant has not
posted a D4 comment. Shared-comment gate is unconfirmed, so properties.md
remains untouched. Teammate proposed schedule is not an accepted commitment;
LLM1/2 outputs and presentation timing are not inferred.

### 2026-12-08: authorized D4 integration and PR14 evidence review

User confirmed the shared-status D4 comment and explicitly requested adding
the agreed definition to properties.md and opening a PR into verification.
This authorizes the necessary scoped commit/push and PR creation for this
checkpoint, overriding the default no-automatic-Git rule only for this request.
It does not authorize merging or unrelated messages/changes.

Applied confirmed D4; inspected PR14 checks.csv35 rows and35 raw verdict
markers. All28 ordinary regression verdicts match SPIN; all14 v1 rows across
L0/L1 PASS atK16. These overlap the22 primary pairs; do not add counts.
ESBMC_PROVENANCE.json now records local inspection and CSV hash; no new
ESBMC execution claimed. Runner future C1 notes no longer say D4 unavailable;
historical CSV/raw notes remain unchanged. Latest user merge08153ce is clean
at start. Final report drafting stays with teammate; no schedule inferred.

PR preflight note: remote verification advanced to1489ab7 (PR15), changing
only CLAUDE.md/esbmc_plan.md account-name wording. Inspected without merging;
no model, shared property or reference changes conflict with this PR.
The initial one-off PR14 grouping assertion confused propertyL1 with levelL1;
corrected to parse the exact tag field, preserving the first comparison output
under comparison-20261208-before-provenance-update. No verification verdict
changed; final checks.csv/raw inspection succeeds.

### 2026-12-14: final PR cleanup and actual reproduction

Ke supplied teammate review and Canvas final-delivery screenshots. Corrected
properties.md to require agreement in a PR both owners review, replacing the
unmaintained shared-doc gate. Replaced44 'the user' occurrences with Ke in
active Markdown, preserving archived raw/snapshots and model/runtime behavior.

Actual reproduce.py fresh-copy rerun exited0:71 cases46PASS25FAIL; every
verdict/depth/CE count matches; wall47.477657s, same installed toolchain.
Confirmed145623 maximum stored states in current primary and new rerun logs,
caseL2-v0-L1-request. Current CSV unchanged. Evidence and final requirements
in FINAL_DELIVERY.md and final-reproduction-20261214. No ESBMC/SUMO rerun.

PR16 remains open/unmerged; PR17 LLM study is confirmed merged by connector.
Retrieved PR17 description only; do not claim its full study locally reviewed.
Actual Overleaf URL/source missing (placeholder supplied); requested URL plus
presentation slot/duration and Canvas timezone. No report edits or final zip
claimed until inputs arrive. Screenshot supersedes old deadline plan: Canvas
Monday23:59 and24h before presentation, each member submits. Need confirm
exact course timezone/slot. No automatic merge or Canvas submission.

### 2026-12-14: final report snapshot reviewed and revised locally

Located verification/report/main.tex at remote verification3b0b5297 (source
blob6ee599b5042ca7442d2ed310c9398ea9b1970d30), not live Overleaf. Prepared
a local revised source/PDF,29 content clarifications plus a float placement
change; compiled and inspected all9 pages. FINAL_REPORT_REVIEW.md and raw
manifest record the source and revision hashes. No joint-report repository
file, Overleaf document or ESBMC/LLM measurements were changed.

Clarified tool-specific coverage, finite-model/fairness scope, original versus
compact lasso, resource subset/units, no shortest-witness guarantee, bounded
LLM2 success, per-tool Python versions, Ke/Codex contribution and no automated
PR16 review. Added actual final71-case rerun;145623 maximum remains confirmed.
Two TODOs deliberately remain: actual final read-through by both authors and
release revision/tag/package integration. The review-source zip is not a full
submission archive. PR cleanup and evidence edits remain local/uncommitted;
no new Git publication, merge, tag or Canvas action at this checkpoint.


## Final narrative workflow agreed with Ke (2026-12-14)

Ke requested section-by-section preparation in `final report.md` before any
transfer into main.tex. The new file is the active final-narrative working
draft; report.md remains the experiment history. Section 1 (objective and
scope) is drafted but awaits Ke confirmation; remaining sections are planned,
not approved. Discuss personal lessons with Ke before writing them. Call the
completed review human review, with truthful AI assistance disclosed separately.
The earlier complete local TeX revision is reference material, not an approved
replacement for the joint master. No TeX, Overleaf or Git mutation was made
as part of this documentation step.


## Final narrative section 1 confirmed (2026-12-16)

Ke approved the simpler Chinese objective/scope narrative and requested an
English translation in `final report.md`. Section 1 now contains that translation
and is marked confirmed. Sections 2-9 remain pending discussion. No main.tex,
Overleaf, shared contract or Git history changes were made.


## Final narrative section 2 confirmed (2026-12-16)

Ke approved the Chinese Python-to-Promela explanation and requested its English
translation. Section 2 is saved and marked confirmed in `final report.md`.
Section 3 (properties, observation points and fairness) is next for Chinese
discussion; it is not yet approved. main.tex and Overleaf remain unchanged.


## Final narrative section 3 confirmed (2026-12-17)

Ke approved the Chinese property/observation/fairness discussion. Its English
translation is saved as confirmed section 3 in `final report.md`. Section 4
(experiments, results and counterexamples) is next for Chinese discussion and
is not yet approved. No main.tex, Overleaf or Git history changes were made.


## Final narrative section 4 confirmed (2026-12-17)

Ke approved the experiments/results/counterexamples Chinese draft. Section 4
is translated into English and marked confirmed in `final report.md`. Section 5
(human review and source/SUMO cross-checks) is next for Chinese discussion and
is not yet approved. main.tex, Overleaf and Git history are unchanged.


## Final narrative section 5 confirmed (2026-12-17)

Ke approved the human-review/source-validation Chinese draft. Section 5 is
translated into English and marked confirmed in `final report.md`. Human
review is attributed to Ke; AI assistance remains for the separate disclosure.
Section 6 (SPIN, ESBMC and simulation comparison) is next for Chinese discussion
and is not yet approved. main.tex, Overleaf and Git history are unchanged.


## Final narrative section 6 confirmed (2026-12-17)

Ke approved the methods-comparison Chinese draft. Its English translation is
saved as confirmed section 6 in `final report.md`; joint report reconciliation
still applies. Section 7 (difficulties and lessons learned) is next for Chinese
discussion. Treat personal reflections as proposed until Ke confirms them.
No main.tex, Overleaf or Git history changes were made.


## Final narrative section 7 confirmed (2026-12-17)

Ke supplied personal reflections about classroom practice, informal checking
becoming systematic, and unexpected defects. Ke approved the Chinese revision
and requested the next-versus-real-time example. Section 7 is translated and
saved in `final report.md`. It explains that Promela execution steps are not
necessarily seconds; counters enforce minimum yellow duration and LTL eventual
completion. Sections 8-9 remain pending. No main.tex or Git history changes.


### Section 7 wording refinement confirmed (2026-12-17)

Ke requested explicit inline `G(Yellow -> F Green)` and `yellow_age >= 3`
expressions in the learning reflection, following the explanation that three
next steps need not equal three seconds. The confirmed English paragraph in
`final report.md` now includes both. main.tex remains unchanged.


## Final narrative section 8 confirmed (2026-12-17)

Ke approved the advantages/limitations/unfinished-work Chinese draft. Its
English translation is saved as confirmed section 8 in `final report.md`.
Section 9 (contributions, AI disclosure and reproduction) remains pending.
No main.tex, Overleaf or Git history changes were made.


## Final narrative section 9 confirmed (2026-12-17)

Ke approved a Ke-only contribution/AI-use/reproduction account. Section 9 is
translated and saved in `final report.md`, with an explicit placeholder for
the teammate to write their own account. All nine Ke sections are confirmed;
the joint master still needs reconciliation, editing and final review before
transfer. No main.tex, Overleaf, commit, push or merge action was performed.


## Local main.tex integration (2026-12-17)

Ke authorized integration of the nine confirmed sections without changing the
teammate's content. Created local verification/report/main.tex from the current
GitHub verification snapshot (blob 6ee599b5042ca7442d2ed310c9398ea9b1970d30).
Updated SPIN content, lasso, Ke contributions/disclosure and added reflections
and reproduction notes. Protected ESBMC/comparison/LLM/shared discussion blocks
are unchanged. See FINAL_TEX_INTEGRATION.md. Compiled preview is 12 pages in
workspace output/spin-final-integration. This is not live Overleaf integration,
publication or final joint approval; existing shared scope concerns remain
for owner discussion. No commit/push/merge.


## SPIN slides updated online (2026-12-17)

Ke authorized two SPIN slides in the shared native Google deck. Slides6/7 now
cover modeling and property/results, with simple English speaker notes for
about110 seconds. Deck now15 pages. All13 other slides are unchanged, ignoring
refreshed image URLs. See PRESENTATION_PLAN.md. Online edits used Chrome after
connector write permission403; saved contents and exported PDF were checked.
No Git operations or report changes in this slide task.


### Slides reframed around actual experiments (2026-12-17)

Ke authorized redesign only of the two SPIN slides, emphasizing actual work
before illustrative concepts. Updated methods/results narrative and speaker
notes; see PRESENTATION_PLAN.md. All13 other slides verified unchanged.
Model/source scope and non-reproduced L0 prefixes remain explicit. Current
online slide titles: SPIN: Modeling and Verification; SPIN: Results and a
Liveness Counterexample. No new experiments or Git operations.


### Shared slide scope corrections authorized

Ke requested edits to SPIN-related content in later joint slides. Clarified
pages8,9,10,12,13,14, leaving ESBMC/LLM technical pages and all other pages
unchanged. Replay counts, fairness, measurement boundaries and proof scope
are now explicit. See PRESENTATION_PLAN.md and scope-corrections artifacts.
No new experiments or Git operations.
