# Final delivery checklist and SPIN handoff

## Course requirements received 2026-12-14

Sources: two Canvas assignment screenshots and the teammate's message supplied
by Ke. These are course requirements/coordination evidence, not authorization
to submit to Canvas, merge branches or send messages.

- Submit one zip or tar containing final report, slides, source code, examples,
  reproduction instructions and other evidence needed to assess the work.
- Every group member must submit a copy individually. Each must be able to
  answer questions about all aspects of the report, including ESBMC and LLMs.
- Report must explain contributions, interesting/time-consuming difficulties,
  strengths/limits of FV, sources/collaboration/AI use and justification, and
  unfinished work. Include relevant extra work as appendices.
- No strict page limit;7-10 pages is typical. A9-page draft is within guidance.
- Screenshot says due Monday11:59PM and24 hours before the presentation. The
  teammate identifies the Canvas date as December14. Canvas course timezone,
  exact presentation slot and talk length are not supplied here. Confirm both
  timing conditions; do not use the later assignment-availability close as due
  time, or reuse the older December18 plan as the final deadline.

## Completed SPIN final rerun

Actual command (repository root, new output path):

```sh
python3 verification/spin/scripts/reproduce.py --output verification/spin/results/raw/final-reproduction-20261214
```

Exit0;71 cases,46PASS/25FAIL; all verdicts, reached depths and counterexample
decision counts match the retained baseline. Wall time47.478 seconds includes
the wrapper's reproduction workflow, not just pan. Current results.csv was not
overwritten. Maximum stored states145,623 for L2-v0-L1-request, independently
found in both primary December7 logs and this rerun. Auxiliary experiments
are excluded from this maximum. This uses the same installed toolchain, not
a fresh-machine installation. No new ESBMC/SUMO run is claimed.

- [Reproduction summary](results/raw/final-reproduction-20261214/summary.json)
- [Exact run output](results/raw/final-reproduction-20261214/run.txt)
- [Current final checkpoint](results/raw/final-reproduction-20261214/final-checkpoint.json)
- [Primary maximum-state evidence](results/raw/final-primary-max-states-20261214.json)

## PR16 review changes

The shared-property amendment rule now requires agreement in a pull request
reviewed by both owners; the abandoned shared-document instruction was removed.
44 occurrences of 'the user' were replaced with Ke in active SPIN Markdown;
reviewer role labels and assistant instructions were clarified. Archived raw
outputs/snapshots are unchanged. Runtime/model/verdicts are unchanged. Teammate
reports independent result/network audits; Codex automatic PR review did not
run, so do not describe this as an automated PR approval.

## Final report review from the GitHub snapshot

Located verification/report/main.tex in GitHub verification commit3b0b5297.
Prepared a local revised9-page source/PDF and change record. The repository
file is an Overleaf snapshot, not a live sync; newer Overleaf edits still need
comparison. See FINAL_REPORT_REVIEW.md for confirmed data and revisions.
Two visible TODOs remain: both authors' actual final read-through, and final
revision/tag after integration. No report was edited online or submitted.
The following sections were examined:

1. Introduction's two-level relation, Figure1 and TableI SPIN claims.
2. SectionV SPIN model/method/results and maximum145,623 states.
3. SectionVI L2 lasso: distinguish original DFS witness, compact policy and
   finite source replay; preserve input premises and model-only infinite proof.
4. SectionVII/TableII/TableIII comparison: current71/46/25 and25v1PASS;
   primary22 paired verdicts versus overlapping28 PR14 regressions.
5. SectionIX issues, SectionsX/XI Promela/manual review: distinguish guided
   assisted review from independent line-by-line audit; preserve Y1 structural
   scope, L0 limitations, finite replay and unrecorded labor metrics.
6. Author contributions and LLM use: Codex-assisted SPIN development/review;
   Claude Code generated initial joint-report draft. Clean-session LLM study
   is separate. LLM results in merged PR17 were retrieved, not independently
   rerun or fully reviewed here.

## Packaging and presentation pending

Await final report PDF/source and slides before producing the final submission
archive. Keep sources and required relative network/route/reference files,
SPIN commands, versions and selected linked evidence. Exclude .git, .venv,
compiled pan binaries, caches and machine-specific temporary files; do not
delete the repository's historical evidence merely to simplify packaging.
Freeze the final code revision and verify the archive can be extracted with
all reproduction inputs present. Teammate owns final ESBMC/SUMO reruns.

Presentation date/length and slide division still need confirmation. A proposed
split is Ke on abstraction/SPIN/fairness/counterexamples, Zehao on ESBMC/LLM,
with both prepared for comparison and limitations questions. This is a proposal,
not an agreed slide count or timing. No archive or submission is complete yet.
