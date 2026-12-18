#!/usr/bin/env python3
"""E10.1c: replay the witnesses of the LLM-1 claims in real SUMO (src v0).

replays.csv lists each distinct witness: constructor parameters and actions. claims.csv maps
every claim of every run to one witness (empty when the claim is that the property holds).
For each witness this script runs verification/common/replay_in_sumo.py on src v0, with all
property monitors on, keeps the full output in raw/<id>.txt, and writes checked.csv: every
claim with the first time SUMO showed each property failing for its witness.

Verdict of a claim:
  reproduced      the claimed property fails in SUMO on the claimed witness;
  not reproduced  it does not (other properties may fail, see other_failures);
  infinite        L2: no finite replay can show it; the witness prefix is replayed;
  no witness      the claim is that the property holds;
  no verdict      the replay could not run (exit code 2 of replay_in_sumo.py).

Usage (repo root, venv active): python verification/esbmc/baselines/llm/find/replay_claims.py
"""
import csv
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[4]
REPLAY = Path("verification/common/replay_in_sumo.py")
FAILURE = re.compile(r"^\s+t=(\d+)s\s+([A-Za-z0-9]+):", re.M)


def run_witness(w):
    args = [str(REPLAY), "--actions", w["actions"].replace(";", ","),
            "--delta-time", w["delta_time"], "--yellow-time", w["yellow_time"],
            "--min-green", w["min_green"], "--max-green", w["max_green"],
            "--env-kwargs", w["env_kwargs"] or "{}"]
    p = subprocess.run([sys.executable] + args, cwd=REPO, capture_output=True, text=True,
                       timeout=600)
    shown = " ".join(a if a and " " not in a and "{" not in a else repr(a) for a in args)
    text = f"$ python {shown}\n(exit {p.returncode})\n{p.stdout}"
    if p.stderr.strip():
        text += "--- stderr ---\n" + p.stderr
    (HERE / "raw").mkdir(exist_ok=True)
    (HERE / "raw" / f"replay_{w['id']}.txt").write_text(text)
    first = {}
    for t, key in FAILURE.findall(p.stdout):
        first.setdefault(key, int(t))
    return p.returncode, first


def main():
    witnesses = {w["id"]: w for w in csv.DictReader(open(HERE / "replays.csv"))}
    results = {}
    for wid, w in witnesses.items():
        code, first = run_witness(w)
        results[wid] = (code, first)
        shown = ", ".join(f"{k}@{t}" for k, t in first.items()) or "none"
        print(f"{wid}  exit {code}  failures: {shown}", flush=True)

    rows = []
    for c in csv.DictReader(open(HERE / "claims.csv")):
        wid, prop = c["replay"], c["property"]
        code, first = results.get(wid, (None, {}))
        if not wid:
            verdict = "no witness"
        elif code == 2:
            verdict = "no verdict"
        elif prop == "L2":
            verdict = "infinite"
        else:
            verdict = "reproduced" if prop in first else "not reproduced"
        others = ";".join(f"{k}@{t}" for k, t in first.items() if k != prop)
        rows.append({**c, "verdict": verdict,
                     "sumo_time": first.get(prop, "") if wid else "",
                     "other_failures": others})
    with open(HERE / "checked.csv", "w", newline="") as f:
        out = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        out.writeheader()
        out.writerows(rows)
    print(f"wrote {HERE / 'checked.csv'} ({len(rows)} claims)")


if __name__ == "__main__":
    main()
