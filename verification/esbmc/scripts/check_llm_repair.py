#!/usr/bin/env python3
"""Check an LLM-repaired controller model (E10.2) without touching results/results.csv.

Each ESBMC run uses the build and runner of run_esbmc.py: the same stub, int abstraction,
loop bounds and default solver. Raw output goes to verification/esbmc/baselines/llm/repair/raw/
and one row per run to verification/esbmc/baselines/llm/repair/checks.csv (the results.csv
columns; a re-run replaces the row with the same tag).

Every FAIL is replayed in CPython on the same built file, with the counterexample's choices
fed back to choose_int(): first the parameters d, mn, mx, then the actions. A FAIL that does
not reproduce is reported as SPURIOUS, and its counterexample must not be sent to the model.

Usage (repo root, venv active; MODEL is a file in verification/esbmc/model/, or v0/v1/v1naive):
    python verification/esbmc/scripts/check_llm_repair.py round MODEL
        The two checks of a repair round: h_G2 with the L1 stub (K = 16), then
        h_G2_param_probe (G2 for every accepted configuration in range, K = 20). When both
        fail, the h_G2 counterexample is the one to send back.
    python verification/esbmc/scripts/check_llm_repair.py regression MODEL
        S1 T1 T2 G1 G2 L1 C1 with the L0 and the L1 stub (K = 16), each compared with v0 under
        the same harness, stub and bound. Only a property that holds for v0 and fails for
        MODEL is a regression: v0 already fails some of them (F1, and F2 with the L1 stub).
    python verification/esbmc/scripts/check_llm_repair.py calibrate
        h_G2_param_probe on v0, v1 and v1naive: expected FAIL, PASS, FAIL.
"""
import argparse
import csv
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import run_esbmc as rb  # noqa: E402
from ce_to_actions import parse as parse_ce  # noqa: E402

OUT = rb.ESBMC_DIR / "baselines" / "llm" / "repair"
RAW = OUT / "raw"
CSV_PATH = OUT / "checks.csv"

ROUND = [("G2-L1", "G2", "h_G2", {"STATIC_PROGRAM": "True"}),
         ("G2-param", "G2", "h_G2_param_probe", {})]
REGRESSION = [("S1", "h_S1"), ("T1", "h_T1"), ("T2", "h_T2"), ("G1", "h_G1"),
              ("G2", "h_G2"), ("L1", "h_L1"), ("C1", "h_C1")]
STUBS = [("L0", {}), ("L1", {"STATIC_PROGRAM": "True"})]
CALIBRATION = [("v0", "FAIL"), ("v1", "PASS"), ("v1naive", "FAIL")]


class _Exhausted(Exception):
    pass


class _Rejected(Exception):
    pass


def cpython_replay(path: Path, ce: dict) -> str:
    """Run the built harness under CPython with the counterexample's choices."""
    lines = path.read_text().rstrip().splitlines()
    assert lines[-1].strip() == "main()", "harness must end with a call to main()"
    code = compile("\n".join(lines[:-1]) + "\n", str(path), "exec")
    queue = [ce["params"][k] for k in ("d", "mn", "mx") if k in ce["params"]] + list(ce["actions"])

    def choose_int(lo, hi):
        if not queue:
            raise _Exhausted()
        v = queue.pop(0)
        if not lo <= v <= hi:
            raise _Rejected(f"choice {v} outside [{lo}, {hi}]")
        return v

    def assume(c):
        if not c:
            raise _Rejected("an assumption fails")

    ns = {"__name__": "__harness__", "nondet_int": lambda: 0, "__ESBMC_assume": assume,
          "__ESBMC_cover": lambda c: None}
    exec(code, ns)
    ns["choose_int"] = choose_int          # override the ESBMC version from traci_stub.py
    try:
        ns["main"]()
    except AssertionError as e:
        return f"reproduced ({e})"
    except (ArithmeticError, LookupError, ValueError) as e:   # ESBMC: uncaught exception
        return f"reproduced ({type(e).__name__}: {e})"
    except _Exhausted:
        return "NOT reproduced (the choices ran out before a violation)"
    except _Rejected as e:
        return f"NOT reproduced ({e})"
    return "NOT reproduced (main() returned)"


def config_of(harness: str, sets: dict) -> str:
    if "param" not in harness:
        return rb.config_string(sets)
    src = (rb.HARNESSES / f"{harness}.py").read_text()
    p = {n: rb.harness_param(src, n, 0) for n in ("D_LO", "D_HI", "MIN_LO", "MIN_HI", "MAX_LO", "MAX_HI")}
    return (f"d{p['D_LO']}..{p['D_HI']}-y3-min{p['MIN_LO']}..{p['MIN_HI']}-max{p['MAX_LO']}..{p['MAX_HI']}"
            + "".join(f";{k}={v}" for k, v in sets.items()))


def write_row(tag: str, row: list):
    rows = []
    if CSV_PATH.exists():
        with CSV_PATH.open(newline="") as f:
            rows = [r for r in csv.reader(f)][1:]
    rows = [r for r in rows if not r[-1].startswith(f"{tag};")] + [row]
    OUT.mkdir(parents=True, exist_ok=True)
    with CSV_PATH.open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(rb.CSV_HEADER)
        w.writerows(rows)


def run_check(args, tag, prop, harness, version, sets, abstraction="int") -> dict:
    try:
        path = rb.build(harness, version, sets, tag, abstraction)
    except SystemExit as e:               # build() stops when a line of INT_REWRITES is missing
        print(f"{tag:30s} ERROR    cannot build: {e}")
        return {"tag": tag, "result": "ERROR", "replay": "", "ce": None, "violated": str(e)}
    out, elapsed, meta, timed_out = rb.run_esbmc(args.esbmc, path, [rb.AUTO], args.timeout)
    RAW.mkdir(parents=True, exist_ok=True)
    (RAW / f"{tag}.txt").write_text(out)
    result = rb.classify_result(out, timed_out)
    ce = parse_ce(out) if result == "FAIL" else None
    replay = cpython_replay(path, ce) if ce else ""
    violated = rb.violated_property(out).replace(f"{rb.BUILD}/", "") if result == "FAIL" else ""
    tool = f"esbmc {rb.esbmc_version(out)}; solver {rb.solvers_used(out)}"
    head = "; ".join(x for x in (tag, violated, f"cpython {replay}" if replay else "") if x)
    k = rb.harness_param(path.read_text(), "K", 16)
    write_row(tag, ["esbmc", prop, version, config_of(harness, sets), f"K={k}", result,
                    len(ce["actions"]) if ce else "", f"{elapsed:.2f}",
                    "" if meta.get("rss_mb") is None else f"{meta['rss_mb']:.0f}",
                    head[:300 - len(tool) - 2] + "; " + tool])
    flag = "  SPURIOUS" if replay.startswith("NOT") else ""
    print(f"{tag:30s} {result:8s} {elapsed:7.1f}s  {replay}{flag}")
    return {"tag": tag, "result": result, "replay": replay, "ce": ce, "violated": violated}


def outcome(r: dict):
    """PASS, FAIL (confirmed in CPython), or None when there is no usable verdict."""
    if r["result"] == "PASS":
        return "PASS"
    if r["result"] == "FAIL" and r["replay"].startswith("reproduced"):
        return "FAIL"
    return None


def shown(r: dict) -> str:
    """The verdict to print and compare: PASS, FAIL (confirmed in CPython), SPURIOUS (a FAIL
    that CPython does not reproduce), or ESBMC's own result (ERROR, TIMEOUT, UNKNOWN)."""
    return outcome(r) or ("SPURIOUS" if r["result"] == "FAIL" else r["result"])


def stem(model: str) -> str:
    return Path(model).stem if model.endswith(".py") else model


def cmd_round(args):
    results = [run_check(args, f"{name}-{stem(args.model)}", prop, harness, args.model, sets, args.abstraction)
               for name, prop, harness, sets in ROUND]
    outcomes = [outcome(r) for r in results]
    if all(o == "PASS" for o in outcomes):
        print("\nBoth checks PASS: the repair loop stops here.")
        return 0
    if None in outcomes:
        print("\nNo verdict for at least one check (error, timeout or a spurious counterexample): "
              "do not send anything; look at the raw output first.")
        return 2
    first = next(r for r in results if outcome(r) == "FAIL")
    print(f"\nSend back the counterexample of {first['tag']}:")
    print(f"  parameters: {first['ce']['params'] or 'the defaults of the harness'}")
    print(f"  actions:    {first['ce']['actions']}")
    print(f"  violated:   {first['violated']}")
    return 1


def cmd_regression(args):
    table = []
    for stub, ssets in STUBS:
        for prop, harness in REGRESSION:
            base = run_check(args, f"reg-{prop}-{stub}-v0", prop, harness, "v0", ssets)
            cand = run_check(args, f"reg-{prop}-{stub}-{stem(args.model)}", prop, harness,
                             args.model, ssets, args.abstraction)
            b, c = outcome(base), outcome(cand)
            status = "no verdict" if b is None or c is None else {
                ("PASS", "PASS"): "holds", ("FAIL", "PASS"): "fixed",
                ("FAIL", "FAIL"): "still fails (v0 too)", ("PASS", "FAIL"): "REGRESSION"}[(b, c)]
            table.append((prop, stub, shown(base), shown(cand), status))
    print(f"\n{'property':9s}{'stub':5s}{'v0':9s}{stem(args.model):16s}status")
    for prop, stub, b, c, status in table:
        print(f"{prop:9s}{stub:5s}{b:9s}{c:16s}{status}")
    regressions = sum(1 for row in table if row[4] == "REGRESSION")
    unknown = sum(1 for row in table if row[4] == "no verdict")
    print(f"\n{regressions} regression(s), {unknown} without a verdict")
    return 1 if regressions else (2 if unknown else 0)


def cmd_calibrate(args):
    ok = True
    for version, expected in CALIBRATION:
        r = run_check(args, f"calib-G2-param-{version}", "G2", "h_G2_param_probe", version, {})
        got = shown(r)               # a spurious FAIL is not the expected FAIL
        ok &= got == expected
        print(f"    expected {expected}, got {got}")
    print("\ncalibration ok" if ok else "\nCALIBRATION FAILED")
    return 0 if ok else 1


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("command", choices=["round", "regression", "calibrate"])
    ap.add_argument("model", nargs="?", help="file in verification/esbmc/model/, or v0 | v1 | v1naive")
    ap.add_argument("--esbmc", default=shutil.which("esbmc") or "esbmc")
    ap.add_argument("--timeout", type=int, default=1800)
    ap.add_argument("--abstraction", choices=["int", "str"], default="int",
                    help="str: verbatim string model, for a repair that changed a line of the "
                         "int abstraction (much slower)")
    args = ap.parse_args()
    if args.command != "calibrate":
        if not args.model:
            ap.error("MODEL is required")
        if args.model not in rb.VERSIONS and not (rb.MODEL / args.model).is_file():
            ap.error(f"no such model file: {rb.MODEL / args.model}")
    return {"round": cmd_round, "regression": cmd_regression, "calibrate": cmd_calibrate}[args.command](args)


if __name__ == "__main__":
    sys.exit(main())
