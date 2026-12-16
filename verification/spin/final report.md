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
| 1 | Verification objective and scope | Draft ready; pending Ke confirmation |
| 2 | Python-to-Promela translation and abstraction | Pending discussion |
| 3 | Properties, observation points and fairness | Pending discussion |
| 4 | Experiments, results and counterexamples | Pending drafting and confirmation |
| 5 | Human review and source/SUMO cross-checks | Pending drafting and confirmation |
| 6 | Comparison with ESBMC and simulation | Pending discussion and joint alignment |
| 7 | Difficulties and lessons learned | Pending Ke's own reflections |
| 8 | Advantages, limitations and unfinished work | Pending discussion |
| 9 | Contributions, AI disclosure and reproduction | Pending confirmation and final integration |

## 1. Verification objective and scope

Confirmation status: proposed text; Ke has not yet approved this section.
Evidence: README.md, MODEL_MAPPING.md, shared properties.md and the retained
formal results. This section introduces the scope, not the experimental verdicts.

### Proposed report text

Our SPIN work studies the traffic-signal control logic of an existing SUMO and
reinforcement-learning system. We focus on phase selection, yellow transitions,
green-duration limits, consistency between the controller and the displayed
signal, and service of both traffic directions. We compare the original
controller (v0) with the controller defined by the shared repair patch (v1).
The original source checkout is not modified by these experiments.

We build an explicit finite-state model in Promela and check it with SPIN.
Instead of training or verifying the DQN, we represent its outputs as
nondeterministic actions. Ordinary checks use the legal actions 0 and 1;
robustness scenarios also include -1 and 2. The model retains the controller
state and the timing behavior needed by the selected properties, rather than
individual vehicles, neural-network weights, rewards or traffic performance.

We use two environment fidelities: L0 omits SUMO's autonomous static signal
program, while L1 includes its behavior before explicit controller takeover.
Here L1 denotes an environment fidelity and must be distinguished from the
property named L1. For the infinite-service property L2, we explicitly model
an ongoing control loop beyond the finite episodes used in the original
application and report the agent-fairness assumptions separately.

A completed SPIN search establishes a property of the finite model under its
stated configuration and assumptions. It does not by itself establish the
correctness of the original Python program or every behavior of SUMO. We
therefore also use human review, reference-trace comparisons and selected
real-SUMO replays to examine the model's correspondence with the implementation.
These checks provide supporting evidence rather than a formal equivalence proof.

### Points for Ke to confirm

- The target is controller logic, not DQN training or traffic optimization.
- Nondeterministic actions cover the stated input domain; they do not represent
  a measured trained-policy distribution.
- v0/v1 and L0/L1 are separate choices; infinite-loop L2 adds an explicit scope
  assumption.
- Model-checking results and implementation-validation evidence have different
  guarantees.

## 2-9. Reserved sections

No report prose is approved for these sections yet. Add one section at a time
using the plan above. Personal learning statements must come from discussion
with Ke, not invented experiences.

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
