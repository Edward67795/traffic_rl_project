# Final report SPIN review (2026-12-14)

## Source and status

Reviewed repository snapshot: verification/report/main.tex at verification commit
3b0b5297fc1e65e496edec7c839e65702236b238; source blob
6ee599b5042ca7442d2ed310c9398ea9b1970d30. The source says it is an Overleaf
snapshot, not a live sync. Revisions are local, not applied to Overleaf or
committed into the joint report branch. Do not overwrite newer teammate edits
without comparing the versions. Original source and patch are preserved.

The revised source compiles to9 pages. It is a review draft, not a final
submission: two visible TODOs remain for actual final human read-through by
both authors and the release tag/packaged revision. They were deliberately
not hidden with finaltrue and were not falsely signed off.

## Confirmed SPIN evidence

- Primary current matrix:71 configurations,46PASS/25FAIL; all25v1PASS.
- Default legal v1:20PASS; five admitted G2 probes PASS, sixth input rejected.
- Trace comparison:96 finite cases/version,18,898 v0 and5,752 v1 records.
- Live validation:38 positive cases,7,131 projected records; one negative control.
- Current finite counterexample replays:11/20 reproduce;9L0 prefixes do not.
- Largest stored-state count:145,623 for L2-v0-L1-request, confirmed in
  December7 raw output and December14 isolated reproduction.
- Final SPIN rerun:71/71 verdicts, depths and CE decision counts match;
 47.478s workflow wall time on the same installed toolchain.
- Original L2 any/request DFS cycle:36 decisions; compact explanatory cycle
 0,2,1,0 is distinct. Finite SUMO repetitions do not prove infinite liveness.
- Primary comparison22 pairs agree; PR14's28 ordinary regressions overlap
  those cases. Do not add them into50 distinct configurations.

## Main revisions

1. Shared ten-property catalogue does not mean both tools check all ten:
   SPIN excludes formal R1/P1; ordinary ESBMC does not check L2.
2. Scope infinite-execution conclusions to the finite ongoing model; distinguish
   assertion/liveness obligations and explicit input fairness.
3. Explain pre-step sampling and constructor/action rejection separately.
4. Identify original versus explanatory lasso and model proof versus finite replay.
5. Correct resource paragraph:22 paired ordinary checks, not all71 searches;
   distinguish peak RSS from pan actual memory and verification from compile time.
6. Say shortest counterexamples are not guaranteed, not that they can never be returned.
7. Limit LLM2 repair success to the tested bounded ranges and regressions.
8. Correct Python setup:ESBMC3.12, recorded SPIN/SUMO3.13.7; add actual
   non-overwriting reproduction command and expected completion criterion.
9. Confirm Ke's contribution to this revision with Codex assistance; retain
   honest guided-review scope and disclose no automated Codex review on PR16.
10. Avoid claiming finite simulation proves fidelity or is the only conceivable
    validation method; clarify bounded waiting L1 is technically safety.

ESBMC/LLM measured values were not altered or independently rerun for this
report review. The ESBMC owner should validate any text about the exact scope
of the induction invariant and LLM ranges against their own evidence.

## Remaining actions before submission

- Ke and Zehao read the revised report, including each other's sections;
  then replace the final-human-review TODO with what actually occurred.
- Complete PR16 integration, choose/freeze the packaged revision and create
  a tag only if agreed; replace the release TODO after that actually happens.
- Resolve Overleaf-versus-GitHub newer edits before importing this source.
- Provide final slides; confirm presentation slot/length and Canvas timezone.
- Build one final zip/tar with report,slides,code,examples and reproduction
  instructions; each member submits a copy. This review-source zip is not that
  complete project submission package.
- Canvas's December14 Monday23:59 and24h-before-presentation conditions
  supersede the older December18 planning date; confirm actual course timezone.

## Files

revised/main.tex: complete revised LaTeX source.
revised/main.pdf: rendered9-page review preview.
main-review.patch: full textual difference from the GitHub source snapshot.
changes.json: replacement-by-replacement rationale.
Original figure is included under revised/figures; no bibliography file is needed.
