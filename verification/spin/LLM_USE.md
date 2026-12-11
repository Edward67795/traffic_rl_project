# SPIN LLM-use record for the final report

## Recorded use

Under Ke's direction, OpenAI Codex assisted with source inspection, Promela
model/property construction, scripts, actual local verification/source replay,
experimental records and report wording. Generated artifacts were checked with
SPIN runs, monitor controls, reference trace comparisons and finite SUMO replay.
Ke accepted ten guided review discussions assisted by Codex, documented in
人工审核.md. This is not an independent line-by-line audit or formal abstraction
proof. Y1 was resolved within the fixed transition-system scope, with no
independent yellow-direction monitor added.

The teammate clarified that Claude Code generated the initial joint report
draft from project material. Codex subsequently checked SPIN facts and revised
wording. Earlier text "initially drafted by Zehao" must be corrected. Attribute
human editing and review only where it actually occurred; the ESBMC owner must
confirm their own tool-use details.

## Distinguish assistance from LLM experiments

This long-running, repository-informed Codex session is development assistance,
not a clean-session LLM-1 trial. It cannot be substituted for an independently
collected bug-finding response. LLM-1/LLM-2 outputs, model names, trial counts,
settings and outcomes must be supplied by their experiment owner. None is
invented here. LLM-3 can discuss documented benefits/limits of this workflow.

## Unrecorded quantities

Human implementation hours, tokens/cost totals, time saved and independent
human-versus-LLM productivity baselines were not recorded. Do not estimate or
claim measured gains. File size/line counts do not stand in for labor.

## Suggested final-report wording

OpenAI Codex assisted the SPIN implementation, execution scripts and technical
writing under Ke's direction. Formal results were obtained from actual SPIN
runs; reference comparisons and finite SUMO replays supplied additional checks.
Ke completed guided review discussions of the presented code and evidence with
Codex assistance, within the limitations documented in the review record.
Claude Code generated the initial joint report draft; subsequent SPIN fact
checking and wording revisions used Codex. This development assistance is
reported separately from the clean-session LLM experiments.
