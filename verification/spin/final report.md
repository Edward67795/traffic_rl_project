# SPIN final report working draft

Status: section-by-section preparation with Ke. This document is the working
source for the SPIN contribution to the joint final report. Do not copy the
whole document into main.tex until Ke has confirmed the sections and both
owners have reconciled the current joint master.

## Editing and evidence rules

- Keep this final narrative separate from report.md, the experimental history.
- Use English for report text; discuss and confirm sections with Ke in Chinese.
- Mark proposed text as pending until Ke explicitly confirms it. Technical
  evidence checks do not substitute for Ke's approval of personal reflections.
- Describe Ke's completed review as human review. Disclose Codex assistance
  accurately in the separate AI-use statement; do not claim an independent audit.
- Draft objective details from code and retained outputs. Record personal
  learning and difficulties only after discussion with Ke.
- Preserve model scope, assumptions and unsuccessful results. Do not claim
  source-level correctness from finite-model PASS or finite replay agreement.
- No automatic changes to main.tex, Overleaf, shared contracts or Git history.

## Section plan and confirmation status

| Section | Content | Status |
|---|---|---|
| 1 | Verification objective and scope | Confirmed by Ke; English translation saved (2026-12-16) |
| 2 | Python-to-Promela translation and abstraction | Confirmed by Ke; English translation saved (2026-12-16) |
| 3 | Properties, observation points and fairness | Confirmed by Ke; English translation saved (2026-12-17) |
| 4 | Experiments, results and counterexamples | Confirmed by Ke; English translation saved (2026-12-17) |
| 5 | Human review and source/SUMO cross-checks | Confirmed by Ke; English translation saved (2026-12-17) |
| 6 | Comparison with ESBMC and simulation | Confirmed by Ke; English translation saved (2026-12-17); reconcile with joint report |
| 7 | Difficulties and lessons learned | Confirmed by Ke; English translation saved (2026-12-17) |
| 8 | Advantages, limitations and unfinished work | Confirmed by Ke; English translation saved (2026-12-17) |
| 9 | Contributions, AI disclosure and reproduction | Ke-only text confirmed; teammate contribution pending (2026-12-17) |

## 1. Verification objective and scope

Confirmation status: Ke approved the Chinese wording on 2026-12-16 and
requested its English translation for this report.
Evidence: README.md, MODEL_MAPPING.md, shared properties.md and the retained
formal results.

### Confirmed report text

In this project, we are responsible for using SPIN to verify the traffic-signal
control system. The system uses reinforcement learning to choose traffic-signal
actions. We focus on whether the signal behavior after these actions meets the
requirements, such as passing through yellow when changing direction, keeping
green durations within the required limits, and providing green signals to both
directions repeatedly. We compare the original version, v0, with the repaired
version, v1, to see how the verification results change after the fixes.

To use SPIN, we first translate the Python control logic into a Promela model.
We use nondeterministic choices to represent the actions that the agent may
produce. Ordinary scenarios consider the legal actions {0, 1}, while additional
scenarios include the invalid actions {-1, 2} to check how the controller handles
these inputs. This lets us check the control behavior under different action
sequences without retraining the reinforcement-learning model.

During modeling, we also consider SUMO's built-in static signal program. We
build an L0 model that omits this program and an L1 model that includes its
behavior before the controller takes over. This lets us examine whether these
environment details affect the results. For the property that both directions
receive green infinitely often, we model the control loop as running
continuously and check it both with and without action-fairness assumptions.

SPIN checks the model that we have built. A PASS means that a complete search
found no violation of the selected property under the corresponding parameters
and assumptions. It does not mean that all behavior of the original system has
been proved correct. We therefore also carry out human review, trace comparisons
and selected SUMO replays to check whether the model reflects the relevant
behavior of the original code. These checks help us understand and assess the
model, but they do not replace a formal proof of equivalence between the model
and the original program.

## 2. Python-to-Promela translation and abstraction

Confirmation status: Ke approved the Chinese wording on 2026-12-16 and
requested its English translation for this report.
Evidence: MODEL_MAPPING.md, models/controller.pml, models/properties.pml and
reference-trace comparison records.

### Confirmed report text

We started by reading the parts of the Python controller related to signal
switching, then represented these behaviors as states and transitions in
Promela. We kept information such as the direction recorded by the controller,
the displayed signal, green duration and waiting time. Vehicle positions,
reward calculations and neural-network parameters do not directly determine
the properties we check, so we left them out of the model.

One detail that needed care was that the controller's recorded state and the
displayed signal could not simply be represented by the same variable. For
example, during initialization, the original version leaves SUMO's static
signal program running. The displayed signal can change without a matching
change in the direction recorded by the controller. A model with only one
current-direction variable would not represent this mismatch and could miss
related problems. We therefore recorded the internal state and the displayed
state separately.

The handling of time also needed to match the original code. An ordinary
decision advances delta_time seconds. If a switch occurs, it first includes
yellow_time seconds of yellow. We represented these processes using one-second
time steps so that we could check yellow duration and whether the actual green
lasted too long. We also preserved how the original code updates its different
counters. For example, the original version advances total time during yellow
without increasing its internal phase-duration counter. Keeping this behavior
in the model lets us examine problems in the original program.

We represented the agent's actions using nondeterministic choices. At each
decision, the model can choose any action in the specified input domain, and
SPIN explores the behavior resulting from these choices. We also preserved the
original version's handling of invalid actions. In the v1 model, we added the
parameter checks, invalid-action rejection and maximum-green control specified
by the shared patch so that we could compare the two versions.

To keep the state space finite, we used saturation limits for counters that
would otherwise keep increasing. Once a counter has passed the range needed
by the relevant comparisons, it stops increasing. This must preserve both the
ability to detect a property violation and the later control decisions. We did
not let counters overflow and return to zero, because that could make a state
that has already exceeded a time limit appear normal again.

After building the model, we used human review and trace comparisons under the
same action sequences to check whether the relevant Python and Promela states
matched. This helped us identify omissions and differences at time boundaries.
It also helped us understand that using SPIN involves more than writing
properties: we also need to check carefully that the model represents the
parts of the original program that matter to those properties.

## 3. Properties, observation points and fairness

Confirmation status: Ke approved the Chinese wording on 2026-12-17 and
requested its English translation for this report.
Evidence: shared properties.md and models/properties.pml.

### Confirmed report text

After building the model, we needed to turn the expected traffic-signal behavior
into properties that could be checked. Following the shared specification, we
checked S1, T1, T2, G1, G2, L1, L2 and C1 in SPIN. These properties cover
conflicting greens, yellow transitions, green duration, waiting time, continued
service and state consistency.

For problems that can be detected at a particular point in an execution, we
mainly used assertions. For example, G1 checks whether an actual green has
lasted at least the minimum time when it ends, G2 checks whether green duration
exceeds the maximum, and L1 checks whether either direction has waited too
long. If an assertion fails, SPIN provides an execution path leading to the
error so that we can examine how it happened.

For requirements about later behavior, we used linear temporal logic, or LTL.
For example, T2 checks that yellow lasts at least three seconds and is followed
by the opposite green, and also requires yellow to end eventually. L2 requires
both the north-south and east-west directions to receive green infinitely
often. These properties require us to consider continuing behavior rather
than a single state.

The observation point also matters. Properties about yellow and actual green
duration need observations at one-second intervals. For C1, we follow the D4
agreement confirmed by both owners and check consistency between the internal
direction and displayed signal only after a step() returns normally. If a
decision includes yellow, the check occurs after both yellow and the following
regular interval have completed. This avoids treating a temporary difference
during a normal transition as an error.

For L2, we also needed to state the action-fairness assumptions. We checked
three cases: no fairness assumption; requests for both directions occurring
infinitely often; and requests for both directions occurring infinitely often
when the internal minimum-green condition is satisfied. The last two assumptions
are different. Even a frequent request may always arrive when switching is
blocked, so it does not necessarily result in actual green service. We wrote
these conditions explicitly in LTL instead of assuming that the agent would
always choose actions fairly.

This part helped us understand that specifying a property requires more than
stating the desired behavior. We also need to define what is observed, when it
is observed and under which conditions it should hold. For example, although
L1 is listed among the project's liveness properties, exceeding a fixed waiting
time can be detected in a finite execution. We therefore implement it as a
bounded-wait safety check. These details are needed to interpret PASS, FAIL
and the counterexamples correctly.

## 4. Experiments, results and counterexamples

Confirmation status: Ke approved the Chinese wording on 2026-12-17 and
requested its English translation for this report.
Evidence: results/results.csv, FINAL_DELIVERY.md, ALIGNMENT_20261207.md and
retained finite and cyclic counterexample records.

### Confirmed report text

After completing the model and properties, we ran verification for both v0 and
v1. The final result table contains 71 checks: 46 PASS and 25 FAIL, with no
UNKNOWN, TIMEOUT or ERROR. Each check corresponds to one property under a
specific configuration, so 25 failed checks do not mean 25 different bugs.
The same problem can cause properties to fail in several scenarios.

The original version, v0, has 46 checks: 21 PASS and 25 FAIL. The repaired
version, v1, has 25 checks, all of which PASS. However, the two versions have
different numbers of checks because v1 rejects some inputs allowed by v0.
For example, yellow times below three seconds, invalid actions and disallowed
timing combinations require separate rejection checks. Rejecting an input must
not be counted as a normal-operation property PASS.

We examined the counterexamples produced by SPIN rather than relying only on
the result table. One clear example is the zero-yellow scenario. The original
version can move directly from one direction's green to the other direction's
green, so T1 fails. T2 can still PASS in this scenario because no yellow is
actually sampled, and the conditional yellow requirement is never triggered.
This shows why a PASS needs to be interpreted together with the precise
property definition and the other checks.

Another example involves SUMO's static signal program. In one G1
counterexample, the controller's internal timer already permits a switch, but
the displayed east-west green has lasted only nine seconds, below the required
ten seconds. This shows that the difference between internal timing and actual
green duration affects verification. Combining these quantities in the model
could hide the problem.

For L2, a SPIN counterexample contains a path into a cycle and a cycle that can
repeat indefinitely. In the scenario that includes invalid actions, we found
that one direction can remain without green even when requests for both legal
directions occur infinitely often. Requests can repeatedly arrive when switching
is blocked, while invalid actions affect the internal state and timer. This
example helped us understand the difference between recurring requests and
actual service.

Of the 25 failed checks, 20 have finite counterexamples and five have cyclic
counterexamples. We retained the commands, raw outputs, model snapshots and
counterexample records for later inspection. On December 14, we reran all 71
checks using the reproduction script. The verdicts, search depths and
counterexample decision counts matched the archived results. This rerun used
the tool environment already installed on the same machine, so it demonstrates
repeatability in that environment rather than reproduction on a fresh setup.

## 5. Human review and source/SUMO cross-checks

Confirmation status: Ke approved the Chinese wording on 2026-12-17 and
requested its English translation for this report.
Evidence: 人工审核.md, MODEL_MAPPING.md, ALIGNMENT_20261207.md and the linked
reference-trace and real-SUMO validation records.

### Confirmed report text

After running SPIN, we also needed to check whether the model represented the
relevant behavior of the original program. SPIN searches the Promela model,
so a PASS may say little about the original program if the model leaves out
important behavior. We therefore used human review, reference-trace comparisons
and real-SUMO replays to examine the model from different angles.

I completed the human review in ten rounds, covering initialization, action
handling, yellow transitions, time counters, property observation points,
fairness assumptions and counterexample interpretation. During the review, I
used code excerpts and existing experiment records to check the modeling
choices one by one. For example, we discussed how counters change during yellow
and why the internal direction and displayed signal need separate variables.
These checks helped me understand the meaning of the model's variables and
transitions more clearly.

We also discussed whether the yellow direction could alternate during the
three-second interval and whether it matched the preceding green. By inspecting
all places that change the signal in the current model, we confirmed that its
transition rules do not allow the yellow direction to alternate during that
interval. This conclusion follows from the current model structure; we did
not add a separate property to check it independently. If the signal-transition
rules change, this conclusion needs to be checked again.

Alongside human review, we ran the Promela model and the Python reference
implementation with the same action sequences and compared the relevant
states. Both v0 and v1 were checked using 96 finite trace cases. The comparisons
matched across 18,898 records for v0 and 5,752 records for v1. The different
record counts are partly due to v1 rejecting some inputs early, so these figures
do not represent identical execution coverage.

To examine behavior beyond the reference implementation, we also ran checks
using the original Python controller and real SUMO. Across 38 positive cases,
7,131 selected state records matched the expected behavior. We also retained
one L0 test with an expected mismatch to show that omitting the static signal
program affects correspondence between the model and SUMO.

Of the 20 finite failure counterexamples in the current result table, 11
reproduced the target violation when replayed in the actual program with SUMO.
The other nine L0 counterexample prefixes did not reproduce the target
violation. We retained and explained these differences. Failure to reproduce a
violation does not mean the original program has passed the property, nor does
it cancel a FAIL in the model. It shows that environmental abstraction needs
to be considered when interpreting the results.

These checks increased our confidence in the model and helped us understand
the scope of formal verification results. Human review and finite trace
comparisons can examine some correspondences and reveal modeling problems,
but they do not prove that the model and original program are equivalent
across all executions.

## 6. Comparison with ESBMC and simulation

Confirmation status: Ke approved the Chinese wording on 2026-12-17 and
requested its English translation for this report. Reconcile the final wording
with the joint comparison section during integration.
Evidence: TOOL_COMPARISON.md and results/comparison-20261208-pr14/.

### Confirmed report text

We used SPIN and ESBMC to check the same control system, but the two approaches
differ in how they model behavior and what their results mean. For SPIN, we
first translate the control logic into Promela and then explore the states and
transitions of the finite model. The ESBMC work uses a model extracted from the
Python controller and bounded model checking to look for violations within a
specified number of decisions. Both approaches need to explain which behaviors
their models retain and under which conditions the checks are performed.

To compare results, we aligned the property, version, timing parameters, action
domain and environment fidelity. We obtained 22 paired ordinary checks, and all
22 verdicts agreed. However, agreement does not mean identical proof scope.
A SPIN PASS comes from a complete search of the selected finite model, whereas
an ordinary ESBMC bounded-check PASS means that no violation was found within
the specified bound. The ESBMC work also includes induction experiments, which
must be described separately from these ordinary bounded checks.

In this project, SPIN was useful for expressing properties about continuing
behavior. For example, we can use LTL to require both directions to receive
green infinitely often and use cyclic counterexamples to study executions
where a direction remains unserved. The ESBMC work also includes symbolic
parameter checks that consider multiple parameter values within a specified
domain. Our few fixed-parameter SPIN probes do not establish the same kind of
parameter-range result. This shows how the tools provide evidence from
different perspectives.

We also compared their counterexamples. The same problem can produce witnesses
of different lengths. For example, both tools found premature green termination
in the static-signal scenario, but reached the violation after different numbers
of decisions. This depends on the search method and execution path. A shorter
counterexample alone does not make a result more correct, and we do not assume
that all recorded counterexamples are shortest witnesses.

Runtime and memory also require care. Our primary SPIN timing records cover
only the verifier search, while ESBMC timing includes front-end processing and
solving. The memory measurements also use different definitions. We therefore
retain these measurements but do not directly calculate speedup or memory-saving
ratios from them.

Compared with model checking, SUMO simulation shows how a particular action
sequence executes in the actual simulation environment, which is useful for
replaying and explaining counterexamples. However, finite simulations cover
only the paths actually run. They cannot establish that other action sequences
satisfy a property or prove a service requirement over infinite executions.
Model checking systematically explores behavior allowed by the model, but its
conclusions still depend on the correspondence between the model and the
original system.

These comparisons helped us understand that counting PASS results or comparing
speed is not enough. We need to explain what each method checks, how strong a
conclusion its results support and which behaviors remain outside its coverage.

## 7. Difficulties and lessons learned

Confirmation status: based on Ke's own three reflections and approved Chinese
revision, including the final next-versus-time explanation confirmed on
2026-12-17. English translation saved for later joint-report integration.
Evidence for examples: properties.pml, MODEL_MAPPING.md and the G1 real-SUMO
replay records. These are Ke's reflections, not automatically both authors' views.

### Confirmed report text

One thing I enjoyed about this project was how naturally it let us put classroom
ideas into practice. Traffic signals have clear timing requirements, so the
state transitions and temporal logic felt close to the exercises we had done
in class. I initially thought of using three next operators to say that green
should appear three seconds after yellow starts. I then realized that this
requires each step to represent one second. Our model also has assignments and
condition checks, so three next steps do not necessarily mean three seconds.
We therefore expressed the requirements separately. We write "yellow eventually
changes to green" as `G(Yellow -> F Green)`, meaning that whenever yellow occurs,
green eventually follows. To express "yellow lasts at least three seconds," we
track time and check `yellow_age >= 3` when yellow ends. This helped me understand
the difference between the next step in a logical execution and actual elapsed
time, and why temporal logic and timing checks need to work together. Studying
these ideas in class while applying them to the project made the course feel
practical and helped me understand the material more deeply.

Over roughly six years of studying computer science, we have written many
programs and completed different kinds of projects. After writing code, we
would already think of possible problems and run a few examples to see whether
the answers were correct. We therefore had some awareness of checking programs
before studying verification systematically, but our checks were often informal
and based on personal experience. This course helped us turn a concern such
as "something might go wrong here" into a clear property and a repeatable check.
For example, instead of only worrying that one direction might wait too long,
we specified the default waiting limit as 60 + 2 * 3 = 66 seconds and checked
it every simulated second. The original version allows an execution that keeps
north-south green until the east-west waiting counter reaches 67 seconds,
triggering an assertion. This made an informal concern into a requirement with
a concrete limit and a counterexample. It also helped me see why checking a few
examples is not enough for more complex software, and gave me a foundation for
more systematic verification of larger systems.

Before starting verification, I expected the original project to have relatively
few problems because we had considered many cases and carefully checked and run
the program during development. However, verification still revealed several
issues we had missed. One memorable example involved minimum green duration.
In a counterexample, east-west green starts at time 136 seconds and changes to
yellow at time 145 seconds. It lasts only nine seconds, below the required ten.
The controller's internal timer already permits the switch, but that timer is
not the same as the duration of the displayed green. This violation was also
reproduced in real SUMO. It showed me that having a timing check in the code
does not necessarily mean it checks the quantity we actually care about.

We then compared the original and repaired versions and checked the relevant
properties again. This process showed me that a program running correctly in
common scenarios does not mean that every other allowed execution meets its
requirements. We also need to distinguish problems found in the model from
those reproduced in real SUMO. For me, the main benefit was not just learning
to run a verification tool, but learning to express expected behavior as clear
properties and explain the results using code, counterexamples and modeling
assumptions.

### Integration note

Keep the next/time discussion as plain prose in the learning section. Exact
property definitions belong in the technical section. Three next operators
are a classroom illustration, not an implemented SPIN claim. Distinguish an
exactly-three-second requirement from our at-least-three-second yellow check.

## 8. Advantages, limitations and unfinished work

Confirmation status: Ke approved the Chinese wording on 2026-12-17.
English translation saved for later joint-report integration.
Evidence: MODEL_MAPPING.md, results/results.csv, ALIGNMENT_20261207.md and
FINAL_DELIVERY.md.

### Confirmed report text

One advantage of SPIN in this project is that it systematically explores the
different action sequences allowed by the model, rather than checking only a
few examples we choose manually. When a property fails, it also produces a
counterexample that helps us understand how the problem occurs. For continued
service requirements, cyclic counterexamples let us examine long-term behavior
that ordinary finite simulations cannot directly establish.

However, these advantages depend on the model we build. We abstract away the
neural network, vehicle movement and traffic efficiency, so our results mainly
concern signal-control logic. Although all 25 formal checks for the repaired
version pass, this only establishes the checked properties under those
configurations and modeling assumptions. It does not establish correctness of
the original system for every parameter choice and environment.

We also found that environment details affect the results. Some L0
counterexamples did not reproduce the target violation in real SUMO, showing
that omitting the static signal program changes some execution behaviors.
Human review, trace comparisons and SUMO replays helped us examine these
differences, but we have not completed a formal equivalence proof between the
model and the original program. Also, L2 uses a continuously running control
loop, while the original system has finite training episodes. Its results
therefore describe long-term behavior in that extended model.

We have completed the planned SPIN modeling, property checks, counterexample
analysis and repeat execution in the existing environment. Areas not covered
include a broader range of parameter combinations, different intersections
and signal programs, and guarantees about the reinforcement-learning policy
itself. Future work could extend these areas while further checking the
correspondence between the model and the actual system. Stating these limits
makes the scope of our results clear, beyond simply reporting PASS and FAIL.

## 9. Contributions, AI disclosure and reproduction

Confirmation status: Ke approved the Ke-only Chinese wording on 2026-12-17.
English translation saved. The teammate's account is intentionally not drafted.
Evidence: 人工审核.md, LLM_USE.md, FINAL_DELIVERY.md and retained run records.

### Confirmed report text: Ke's contribution only

I am mainly responsible for the SPIN/Promela part of the project. This includes
understanding the original control logic, confirming the modeling scope and
verification properties, analyzing counterexamples, and reviewing the
correspondence between the model and the original program. I completed ten
rounds of human review, discussing and confirming initialization, signal
switching, timing, fairness assumptions and result interpretation. I also
contributed to the comparison materials for SPIN and ESBMC.

For the SPIN work, I used Codex to help read code, write the Promela model and
execution scripts, organize experimental data, and draft and revise
documentation. When I did not understand something, I worked through it by
discussing it and examining code excerpts and counterexamples. I provided the
personal learning reflections in this report, and Codex helped organize and
translate them. AI assistance does not itself establish a verification result:
PASS, FAIL and the associated measurements are based on actual tool outputs,
and I confirmed the judgments recorded in the human review.

To support reproduction, I retained the SPIN models, execution scripts, tool
versions, result table, raw logs and counterexample records, and provided
instructions in the README. The reproduction script reruns checks in an
isolated copy to avoid overwriting existing results. On December 14, all 71
SPIN checks were rerun, and their verdicts, search depths and counterexample
decision counts matched the archived results. This rerun used the tool
environment already installed on the same machine rather than a fresh setup.

### Teammate contribution: intentionally pending

The text above describes only Ke's contribution, AI use and SPIN reproduction
work. The teammate's personal contribution, AI-use disclosure and ESBMC
reproduction account have not been written here. The teammate should supply
these details before final joint-report integration.

## Evidence navigation

- Experimental history: [report.md](report.md).
- Model mapping: [MODEL_MAPPING.md](MODEL_MAPPING.md).
- Current verdict table: [results/results.csv](results/results.csv).
- Human review: [人工审核.md](人工审核.md).
- Tool comparison: [TOOL_COMPARISON.md](TOOL_COMPARISON.md).
- Final reproduction and delivery: [FINAL_DELIVERY.md](FINAL_DELIVERY.md).
- Earlier joint-report editorial review: [FINAL_REPORT_REVIEW.md](FINAL_REPORT_REVIEW.md).
  That local full-report revision is a reference, not the approved master for
  this new section-by-section workflow.
