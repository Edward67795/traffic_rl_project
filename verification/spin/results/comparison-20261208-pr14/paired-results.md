# Paired ordinary checks

| ESBMC case | SPIN case | ESBMC | SPIN | ESBMC bound | SPIN reached depth |
|---|---|---|---|---|---|
| S1-v0 | S1-v0-default | PASS | PASS | K=16 | depth=1117 |
| T1-v0 | T1-v0-default | PASS | PASS | K=16 | depth=1117 |
| T1-v0-y0 | T1-v0-y0 | FAIL | FAIL | K=16 | depth=571 |
| T2-v0 | T2-v0-default | PASS | PASS | K=16 | depth=2235 |
| T2-v0-any | T2-v0-any | FAIL | FAIL | K=16 | depth=2397 |
| G1-v0 | G1-v0-default | PASS | PASS | K=16 | depth=1117 |
| G2-v0 | G2-v0-default | FAIL | FAIL | K=16 | depth=380 |
| L1-v0 | L1-v0-default | FAIL | FAIL | K=16 | depth=408 |
| C1-v0 | C1-v0-default | PASS | PASS | K=16 | depth=1181 |
| C1-v0-any | C1-v0-any | FAIL | FAIL | K=16 | depth=1210 |
| C1-v0-L1 | C1-v0-L1 | FAIL | FAIL | K=16 | depth=277 |
| G1-v0-L1 | G1-v0-L1 | FAIL | FAIL | K=16 | depth=1759 |
| T2-v0-L1 | T2-v0-L1 | FAIL | FAIL | K=16 | depth=1161 |
| G2-v0-L1 | G2-v0-L1 | FAIL | FAIL | K=20 | depth=474 |
| L1-v0-L1 | L1-v0-L1 | FAIL | FAIL | K=20 | depth=1630 |
| S1-v1 | S1-v1-L1 | PASS | PASS | K=16 | depth=910 |
| T1-v1 | T1-v1-L1 | PASS | PASS | K=16 | depth=910 |
| T2-v1 | T2-v1-L1 | PASS | PASS | K=16 | depth=1821 |
| G1-v1 | G1-v1-L1 | PASS | PASS | K=16 | depth=910 |
| G2-v1 | G2-v1-L1 | PASS | PASS | K=16 | depth=932 |
| L1-v1 | L1-v1-L1 | PASS | PASS | K=16 | depth=999 |
| C1-v1 | C1-v1-L1 | PASS | PASS | K=16 | depth=954 |

Generated from archived CSV/raw/metadata evidence, not new verification runs.
Agreement is of verdicts only; bounded versus exhaustive-model guarantees differ.
