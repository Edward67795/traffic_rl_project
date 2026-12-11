# Human review checklist

Status: **guided SPIN review accepted within the documented scope**. The joint comparison has been assembled; final joint owner review remains pending. Automated checks alone are not
human approval; decisions below follow the user's explicit responses during
ten guided sessions, not independent inspection of every source line.

Reviewer: Ke (user), assisted by OpenAI Codex. Date: 2026-12-07.
See [review notes](人工审核.md) for evidence, decisions and qualifications.
This is not a general abstraction proof or full joint-project sign-off.

| Topic | Evidence to inspect | Human decision |
|---|---|---|
| v0 correspondence | MODEL_MAPPING; original _apply_action/_set_phase/_set_yellow_phase/reset/step | Accepted in guided review: Rounds1-2 |
| v1 exact patch | VERSION branches against FIX-1..4; rejection before forcing | Accepted in guided review: Rounds1-3 |
| Phase abstraction | Four exact strings, protected vs permissive greens; link/request mapping | Accepted in guided review: Rounds4,7,10; fixed-codebook scope |
| Static timing | Initial43 samples and subsequent42/3/42/3; real SUMO records | Accepted in guided review: Round7 |
| Time semantics | Pre-second vs post-decision sampling; yellow0 not an observed interval | Accepted in guided review: Rounds1-2,4-7 |
| Clock abstraction | Saturation preserves selected guards and bad thresholds; no wraparound | Accepted in guided review: Rounds5,7 |
| Property meanings | Assertions/LTL, direction symmetry, C1 confirmed D4 boundary | Accepted in guided review: Rounds4-6,8,10; Y1 structural |
| Fairness | Request events and eligibility; conditional vs unconditional L2 | Accepted in guided review: Round8 |
| Infinite model | Positive-time ongoing loop; omitted real episode termination | Accepted in guided review: Round8 |
| Rejection | Constructor/action errors are not normal operation PASSs | Accepted in guided review: Round3 |
| Counterexamples | Finite/loop lengths; original and illustrative witnesses; source reproductions | Accepted in guided review: Round9 |
| Residual defect | Old patch admitted delta12/min0/max11; current patch rejects it; inspect both records | Accepted in guided review: Round3; current patch rejection |
| Proof strength | Model checking vs finite reference tests vs actual SUMO observations | Accepted in guided review: Rounds8-9 |
| Joint comparison | ESBMC supplied evidence, aligned domains and bounded/unbounded coverage | Assembled in TOOL_COMPARISON.md; final joint owner review/provenance confirmation pending |

Y1 resolution: the user accepted yellow-direction continuity/matching as a
structural guarantee of the current signal-writing rules. T2 still does not
independently monitor arbitrary yellow-direction faults. Revisit if the
transition system or environment fault domain changes. No model changes or
new runs resulted from this resolution. Shared D4 wording was applied on2026-12-08 after the user confirmed the
shared-status comment and authorized editing.
