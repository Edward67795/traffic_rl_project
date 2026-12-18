# SPIN presentation update (2026-12-17)

Native deck: https://docs.google.com/presentation/d/1FsnX8CW9Ycvd37sAEqPc8nSFNloBCMBoZ623Rh-5eXo/edit

Ke authorized replacing the single dense SPIN slide with two editable slides,
retaining the agenda and teammate slides. Current deck has 15 slides.

1. Slide 6, p6: SPIN: From Python to Promela. Control flow, nondeterministic
actions, internal/display state distinction, one-second ticks, L0/L1 and finite
counters.
2. Slide 7, h4cdea02284a9cbff_0_0: SPIN: Properties and Results. Yellow LTL plus
minimum-duration assertion and opposite-green check, L2 fairness modes,
v0 21 PASS/25 FAIL and v1 25 PASS/0 FAIL, separate rejections, validation and
model scope.

Simple English speaker notes added to both pages, targeting about 50 and 60
seconds. Actual timing requires rehearsal. The eight-minute overall target is
Ke's current estimate, not an independently confirmed course requirement.

Direct connector reading succeeded; writing returned 403 and changed nothing.
Authorized edits were completed in Chrome under Ke's existing editable session.
All 13 other slides match the original structural payload after ignoring only
refreshed signed image URLs. Headers, footer/logo and native editable objects
are retained. Exported all 15 pages and visually checked the overview and both
SPIN pages. Automated content inspection: no errors.

Evidence and local preview: workspace output/google-slides-spin-20261217/.
No report/source-code edits, Git commit, push or submission were performed.


## Experimental narrative redesign requested by Ke

Ke found the initial two-slide version too introductory. Reworked only the
two SPIN slides, retaining all other13 slides (structural comparison ignores
only refreshed signed image URLs). Current slide6 is Modeling and Verification:
full workflow, source abstraction, L0/L1, finite counters, eight properties,
assertions/LTL, fairness and C1 observation point. T2 is a supporting example.
Slide7 is Results and a Liveness Counterexample: v0/v1 verdicts,20 finite and
five cyclic failures, compact action loop0,2,1,0 after prefix0,0,2,1,0, request
fairness versus service, and finite validation scope including11/20 reproduced
targets and9 non-reproduced L0 prefixes. This is an explanatory lasso distinct
from the original DFS trail.

Native editable text and objects retained. Slide6 has a new horizontal
workflow and model/checking columns. Simple English notes total about230 words,
targeting55+65 seconds; timing needs rehearsal. Exported both changed pages
and visually inspected them; content checker has no errors. Evidence:
workspace output/google-slides-spin-20261217/raw-redesigned.json,
redesign-completion.json and redesigned/presentation.pdf. No Git operations.


## SPIN-related shared-slide corrections

Ke authorized correction of SPIN-related material after the dedicated SPIN
slides. Changed only current pages8,9,10,12,13,14 (native IDs p7,p8,p9,p11,p12,p13).
Clarified ESBMC11/13 replay attribution versus SPIN11/20, finite G1 witness
source, SPIN L2 with/without agent fairness, finite-model search scope,
non-comparable timing boundaries for22 paired cases, and validation versus
equivalence. On the limitations slide, explicitly limited the K16 statement
to ESBMC v1 ordinary checks and stated SPIN's fixed-parameter finite-model
coverage. Qualified the v1 conclusion and finite versus infinite replay.

ESBMC technical page5, LLM study page11, SPIN pages6/7 and all other non-target
pages remained unchanged (ignoring refreshed signed image URLs). No experiment
values were changed. Native shapes, tables and layouts preserved. All six
modified pages exported and visually inspected; final limitations paragraph
was separately rechecked after removing a phrase-replacement ambiguity.
Preview/change log: workspace output/google-slides-spin-20261217/
scope-corrections/. No Git operations.
