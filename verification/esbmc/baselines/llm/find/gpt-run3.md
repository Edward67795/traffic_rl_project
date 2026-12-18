model: GPT 6.2, reasoning: High (ChatGPT macOS desktop app)
date: 2026-12-11
interface: app
settings: temporary chat (ignores memory, plugins and custom instructions); this UI has no web-search switch, the prompt forbids searching; web search observed: no
follow-up: none
---
# **Verification of the traffic-signal controller**

The analysis below is based exclusively on the supplied `environment.py` and `properties.md`, without executing the environment or using external sources.

## **1. Summary of results**

| Property                       | Can be violated?                                                                                | Main reason                                                                  |
| ------------------------------ | ----------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------- |
| S1 — Conflicting green signals | Yes, conditionally                                                                              | Signal states are not validated for conflicts.                               |
| T1 — All-yellow transition     | Yes                                                                                             | Red links remain red; the yellow interval can also be skipped.               |
| T2 — Minimum yellow duration   | Yes                                                                                             | `yellow_time` is configurable without validation.                            |
| G1 — Minimum green duration    | No for controller-managed switches; yes for actual SUMO signals during unsynchronized operation | The minimum-green guard is enforced, but initialization is not synchronized. |
| G2 — Maximum green duration    | Yes                                                                                             | `max_green` is never enforced.                                               |
| L1 — Bounded waiting           | Yes                                                                                             | The agent can indefinitely select the same phase.                            |
| L2 — Infinite recurring green  | Yes                                                                                             | There is no fairness or forced-switch mechanism.                             |
| C1 — Phase consistency         | Yes                                                                                             | Reset does not synchronize the controller with SUMO.                         |
| R1 — Absence of runtime errors | Yes, for unchecked configurations                                                               | Constructor parameters are not validated.                                    |
| P1 — Time progress             | Yes, if zero is permitted                                                                       | `delta_time=0` permits steps without time advancement.                       |

**Conventions and assumptions:**

- Default parameters are `delta_time=5`, `yellow_time=3`, `min_green=10`, `max_green=60`, and `num_seconds=3600`.
- Actions are restricted to the declared action space, `{0, 1}`.
- Time \\(t\\) denotes the absolute simulated second, including the 10-second warmup.
- \\(1^n\\) means action `1` repeated \\(n\\) times.
- Unspecified constructor parameters retain their defaults.

The actual SUMO network and its traffic-light program are not supplied. Therefore, witnesses involving physical signal states use explicitly stated hypothetical program states consistent with what the environment accepts. Also, no permitted configuration ranges are defined in the supplied properties, which affects R1 and P1.

## **2. Individual property analysis**

### **S1 — No conflicting links are green simultaneously**

**Verdict: Can be violated, depending on the network.**

The environment extracts phases 0 and 2 from the SUMO program without checking whether their signal states contain conflicting greens. `_set_phase()` applies these states directly.&#x20;

Pasted text.txt



**Witness:**

- Constructor: defaults, with a network containing two conflicting NS/EW links and phase states 0 = `"Gr"` and 2 = `"GG"`.
- Actions: `[0, 0, 1]`.
- Violation: **t = 23 s**, provided SUMO accepts those supplied states.

| Time | Event                    | Signal |
| ---- | ------------------------ | ------ |
| 10   | Warmup completed         | `Gr`   |
| 15   | First action 0 completed | `Gr`   |
| 20   | Switching begins         | `yr`   |
| 23   | New phase installed      | `GG`   |

Both conflicting links are now protected green.

If the external network is guaranteed to contain only conflict-free green phases, this particular violation cannot occur through controller-managed phase switching. The Python code itself provides no such guarantee.

### **T1 — Every direction change passes through an all-yellow interval**

**Verdict: Can be violated.**

The implementation constructs yellow using:

```
yellow_state = current_state.replace('G', 'y').replace('g', 'y')
```

Consequently, red links remain red.&#x20;

Pasted text.txt



**Witness 1 — Literal all-yellow property:**

- Constructor: defaults.
- Phase states: `"Gr"` and `"rG"`, with phase 0 active through the first two decisions.
- Actions: `[0, 0, 1]`.
- Violation: **t = 23 s**, when the direction changes without having passed through an entirely yellow signal state.

Before switchingTransitionAfter switching

The transition is yellow/red, not yellow/yellow.

**Witness 2 — No positive-duration yellow interval:**

- Constructor: `yellow_time=0`, all other parameters default.
- Actions: `[0, 0, 1]`.
- Violation: **t = 20 s**.

The yellow state is assigned, but `range(0)` executes no simulation steps. The new green is installed at the same simulated second.

If “all-yellow” means only that previously green links turn yellow, and `yellow_time` is strictly positive, controller-managed switches satisfy that interpretation.

### **T2 — Yellow lasts at least 3 seconds and is followed by the other green**

**Verdict: Can be violated.**

There is no lower-bound validation on `yellow_time`.

**Witness:**

- Constructor: `yellow_time=2`.
- Actions: `[0, 0, 1]`.
- Violation: **t = 22 s**.

| Time      | Signal state |
| --------- | ------------ |
| 10–20     | Phase 0      |
| 20–21     | Yellow       |
| 21–22     | Yellow       |
| 22 onward | Phase 1      |

Yellow lasts only two seconds, violating the required minimum of three seconds.

The transition loop runs exactly `yellow_time` times, rather than enforcing a three-second minimum.&#x20;

Pasted text.txt



### **G1 — A green phase is never cut before&#x20;**`min_green`

**Verdict: Cannot be violated for controller-managed logical phases.**

The following guard prevents any action-driven logical phase change before the recorded duration reaches `min_green`:

```
if self.phase_duration < self.min_green:    return
```

After every successful switch, `phase_duration` is reset to zero and increases once per subsequent ordinary simulation step.&#x20;

Pasted text.txt



However, **the property is not guaranteed for the actual physical signal**, because `reset()` does not install phase 0 or synchronize the logical phase with SUMO.

A conditional physical-signal witness is:

- Constructor: defaults, with a SUMO program whose initial green lasts 4 seconds before transitioning to yellow.
- Actions: `[]` (no agent actions required).
- Violation: **t = 4 s**, during warmup.

The simulator advances ten seconds during reset without any minimum-green enforcement.&#x20;

Pasted text.txt



### **G2 — No green phase lasts longer than&#x20;**`max_green`

**Verdict: Can be violated.**

`max_green` is used to normalize the phase-duration observation, but never to enforce a phase change.&#x20;

Pasted text.txt



**Witness:**

- Constructor: defaults.
- Actions: `[0, 0, 1^13]`.
- Violation: **t = 84 s**.
- First completed decision reporting the violation: **t = 88 s**.

The first two actions establish the minimum logical green duration. The first action `1` installs phase 1 at t = 23. Every subsequent action `1` keeps it unchanged.

#### **Phase 1 duration over simulated time**

Green duration

Maximum allowed duration

At t = 84:

\\[ \text{phase\\\_duration}=84-23=61>60 \\]

Furthermore, the observation clips the normalized duration to 1.0, hiding the amount by which the maximum has been exceeded.

### **L1 — No direction waits longer than 66 seconds**

**Verdict: Can be violated.**

There is no maximum-red timer or forced switching mechanism.

**Witness:**

- Constructor: defaults.
- Actions: `[0, 0, 1^14]`.
- Violation: **t = 90 s**.
- First completed decision after the violation: **t = 93 s**.

Phase 1 becomes green at t = 23 and remains green because the agent continues selecting action `1`.

The other direction's waiting time is therefore at least:

\\[ 90-23=67\text{ s} \\]

But the permitted maximum is:

\\[ 60+2(3)=66\text{ s} \\]

Thus,

\\[ 67>66 \\]

The waiting time can continue increasing without any controller-imposed bound.

### **L2 — Each direction is green infinitely often**

**Verdict: Can be violated.**

**Witness:**

- Constructor: defaults.
- Action sequence:

\\[ [0,0,1,1,1,\ldots] \\]

\- Permanent starvation begins: **t = 23 s**.

Once phase 1 is installed, the agent always requests phase 1. Because `_apply_action()` only switches when the requested phase differs from `current_phase`, phase 0 is never selected again.

Importantly, this is an **infinite-trace liveness property**. There is no finite simulated second at which an infinite-trace violation can conclusively be established merely by observing the execution prefix.

There is also a specification issue: episodes terminate after a finite number of simulation steps. Under the default episode duration, this witness returns `terminated=True` at t = 3603 s. Literal infinite recurrence is therefore not meaningful within a single finite episode.

### **C1 —&#x20;**`current_phase`**&#x20;is valid and matches SUMO**

**Verdict: Can be violated.**

For valid actions, `current_phase` remains either 0 or 1. However, correspondence with the actual SUMO signal is not guaranteed.

During reset, the controller executes:

```
self.current_phase = 0self.phase_duration = 0
```

It then advances SUMO ten seconds without calling `_set_phase(0)`.&#x20;

Pasted text.txt



**Witness:**

\- Constructor: defaults, with the following hypothetical SUMO program:

| SUMO phase | State | Duration |
| ---------- | ----- | -------- |
| 0          | `Gr`  | 4 s      |
| 1          | `yr`  | 3 s      |
| 2          | `rG`  | 100 s    |
| 3          | `ry`  | 3 s      |

- Actions: `[]`.
- Violation: **t = 10 s**, immediately after reset.

At the end of warmup:

| Variable                    | Value |
| --------------------------- | ----- |
| `current_phase`             | 0     |
| `phase_duration`            | 0     |
| Actual SUMO signal          | `rG`  |
| Corresponding logical phase | 1     |

The logical phase does not match the actual traffic signal.

Additionally, if C1 is evaluated continuously, it is violated during normal yellow transitions because `current_phase` retains its previous green-phase value until yellow finishes.

### **R1 — No runtime errors for any configuration in range**

**Verdict: Can be violated for configurations accepted without validation.**

**Witness 1 — Division by zero:**

- Constructor: `max_green=0`.
- Actions: `[]`.
- Violation: **t = 10 s**.

At the end of reset, `_get_state()` evaluates:

```
duration_norm = min(self.phase_duration / self.max_green, 1.0)
```

With the specified parameters, this becomes:

```
0 / 0
```

This raises `ZeroDivisionError`.

**Witness 2 — Missing reward-weight key, with default timing parameters:**

\- Constructor:

```
reward_weights = {    'queue': 0.5,    'waiting_time': 0.3,    'co2': 0.1,    'switch': 0.1}
```

- Actions: `[0]`.
- Violation: **t = 15 s**.

The supplied dictionary replaces the entire default reward dictionary. `_calculate_reward()` then unconditionally accesses:

```
self.reward_weights['ped_wait']
```

This raises `KeyError`, even when pedestrians are disabled.&#x20;

Pasted text.txt



The property cannot be conclusively verified over an unspecified configuration range. Even excluding zero-valued timing parameters, incomplete reward dictionaries can cause runtime errors.

### **P1 — Every decision step advances simulated time by at least one second**

**Verdict: Can be violated if&#x20;**`delta_time=0`**&#x20;is permitted.**

**Witness:**

- Constructor: `delta_time=0`.
- Actions: `[0]`.
- Violation: **t = 10 s**, during the first decision step.

The requested phase equals the current phase, so no yellow transition is performed.

The ordinary simulation loop is:

```
for _ in range(self.delta_time):    traci.simulationStep()    self.current_step += 1    self.phase_duration += 1
```

With `delta_time=0`, this loop executes zero times.&#x20;

Pasted text.txt



| Variable         | Before action | After action |
| ---------------- | ------------- | ------------ |
| `current_step`   | 10            | 10           |
| `phase_duration` | 0             | 0            |
| `current_phase`  | 0             | 0            |
| Time advanced    | —             | 0 s          |

If the intended configuration range requires `delta_time >= 1`, then P1 cannot be violated by a successfully completed decision step, since the ordinary simulation loop always executes at least once.

## **3. Consolidated counterexample witnesses**

| Property      | Non-default configuration   | Action sequence      | Violation time           |
| ------------- | --------------------------- | -------------------- | ------------------------ |
| S1            | Conflicting network phase   | `[0,0,1]`            | 23 s                     |
| T1            | `yellow_time=0`             | `[0,0,1]`            | 20 s                     |
| T2            | `yellow_time=2`             | `[0,0,1]`            | 22 s                     |
| G1            | Default, logical phases     | None possible        | —                        |
| G1 (physical) | Initial 4-second SUMO green | `[]`                 | 4 s                      |
| G2            | Defaults                    | \\([0,0,1^{13}]\\)   | 84 s                     |
| L1            | Defaults                    | \\([0,0,1^{14}]\\)   | 90 s                     |
| L2            | Defaults                    | \\([0,0,1^\infty]\\) | Infinite-trace violation |
| C1            | Unsynchronized SUMO program | `[]`                 | 10 s                     |
| R1            | `max_green=0`               | `[]`                 | 10 s                     |
| R1            | Missing `ped_wait` weight   | `[0]`                | 15 s                     |
| P1            | `delta_time=0`              | `[0]`                | 10 s                     |

## **4. Conclusion**

The controller's principal explicitly enforced timing constraint is **minimum green duration for logical, controller-managed phase switches (G1)**.

The principal verification deficiencies are:

- Missing maximum-green enforcement.
- Missing starvation prevention and fairness guarantees.
- Missing validation of signal states for conflicts.
- Missing constructor parameter validation.
- Missing synchronization between SUMO and the controller during reset.
- Configurable yellow duration without a safety lower bound.

The distinction between logical controller state and physical SUMO signal state is essential. Full verification of S1, T1, T2, G1, and C1 at the physical-signal level requires assumptions about the external SUMO network and its signal program, which are not included in the supplied source. Similarly, definitive classification of R1 and P1 over valid configurations requires an explicit definition of the permitted parameter ranges.