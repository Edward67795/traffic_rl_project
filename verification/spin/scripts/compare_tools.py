#!/usr/bin/env python3
"""Pair supplied ESBMC ordinary checks with SPIN evidence; do not rerun either tool."""
import argparse
import csv
import hashlib
import json
from pathlib import Path
import re

BASE = Path(__file__).resolve().parents[1]
REPO = BASE.parents[1]


def read_rows(path):
    with path.open(newline="") as stream:
        return list(csv.DictReader(stream))


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--output", type=Path, required=True, help="New output directory")
    args = ap.parse_args()
    if args.output.exists():
        ap.error("Use a new output directory; preserve earlier comparison evidence")
    spin_path = BASE / "results/results.csv"
    es_path = REPO / "verification/esbmc/results/results.csv"
    spin = {}
    for row in read_rows(spin_path):
        evidence = BASE / row["notes"].split(";")[0].split("=", 1)[1]
        meta = json.loads((evidence / "metadata.json").read_text())
        if meta["case"] in spin:
            raise ValueError("Duplicate SPIN case")
        spin[meta["case"]] = (row, meta, evidence)
    pairs = []
    unmatched = []
    auxiliary = []
    for row in read_rows(es_path):
        tag = row["notes"].split(";")[0]
        if not re.fullmatch(r"(?:S1|T1|T2|G1|G2|L1|C1)-v[01](?:-any|-y0|-L1|-y0-L1)?", tag):
            auxiliary.append(tag)
            continue
        cfg = re.fullmatch(r"d(\d+)-y(\d+)-min(\d+)-max(\d+)(?:;.*)?", row["config"])
        if not cfg:
            raise ValueError(f"Unsupported config: {tag}")
        delta, yellow, minimum, maximum = map(int, cfg.groups())
        static = "STATIC_PROGRAM=True" in row["config"]
        any_action = "ANY_ACTION=True" in row["config"]
        scenario = "L1" if static else "any" if any_action else "y0" if yellow == 0 else "default"
        case = f"{row['property']}-{row['version']}-{scenario}"
        item = spin.get(case)
        if item:
            sr, sm, sd = item
            expected = {"delta": delta, "yellow": yellow, "min": minimum, "max": maximum}
            if sm["parameters"] != expected or (sm["scenario"] == "any") != any_action:
                item = None
        if item is None:
            unmatched.append({"esbmc_case": tag, "reason": "No matching ordinary SPIN row with the same parameters and input/fidelity domain"})
            continue
        raw = REPO / f"verification/esbmc/results/raw/{tag}.txt"
        output = raw.read_text()
        marker = "VERIFICATION SUCCESSFUL" if row["result"] == "PASS" else "VERIFICATION FAILED"
        if marker not in output:
            raise ValueError(f"ESBMC CSV/raw verdict mismatch: {tag}")
        if sm["result"] != sr:
            raise ValueError(f"SPIN CSV/metadata mismatch: {case}")
        stage_time = sum(c["time_s"] for c in sm["commands"]
                         if c["argv"][0] in ("spin", "cc") and "-a" in c["argv"]
                         or c["argv"][0] == "cc"
                         or c["argv"][0] == "./pan" and any(a.startswith("-m") for a in c["argv"]))
        # The spin invocation above selects generation (-a), not replay (-t).
        stored = re.search(r"([0-9.eE+]+)\s+states, stored", (sd / "verify.txt").read_text())
        pairs.append(dict(property=row["property"], version=row["version"], scenario=scenario,
            delta=delta, yellow=yellow, minimum=minimum, maximum=maximum,
            esbmc_case=tag, spin_case=case, esbmc_result=row["result"], spin_result=sr["result"],
            verdict_agreement=row["result"] == sr["result"], esbmc_bound=row["bound"], spin_depth=sr["bound"],
            esbmc_ce_decisions=row["ce_length"], spin_ce_started_decisions=sr["ce_length"],
            esbmc_wrapper_wall_s=row["time_s"], spin_verify_wall_s=sr["time_s"],
            spin_generate_compile_verify_wall_s=f"{stage_time:.6f}",
            esbmc_peak_rss_mb=row["memory_mb"], spin_pan_actual_memory_mb=sr["memory_mb"],
            spin_stored_states="" if stored is None else str(int(float(stored[1]))),
            esbmc_raw=str(raw.relative_to(REPO)), spin_evidence=str(sd.relative_to(REPO)),
            qualification="Bounded assertions versus exhaustive finite-model check; T2 additionally checks eventual completion in SPIN"))
    if not pairs:
        raise ValueError("No comparable cases")
    args.output.mkdir(parents=True)
    with (args.output / "paired-results.csv").open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(pairs[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(pairs)
    summary = dict(kind="archived-evidence-comparison-not-new-tool-execution", paired_cases=len(pairs),
        agreeing=sum(p["verdict_agreement"] for p in pairs),
        unmatched_ordinary_esbmc=unmatched, excluded_nonordinary_esbmc=auxiliary,
        source_sha256={str(p.relative_to(REPO)): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in [spin_path, es_path, Path(__file__).resolve(), REPO / "verification/esbmc/model/v1_fix.patch"]},
        limitations=["Supplied ESBMC runs were not independently rerun", "No archived ESBMC source digest is inferred from current files",
                     "Verdict agreement does not equate proof strength or establish source correctness",
                     "Time/memory columns have different definitions; no speedup or memory ratio is claimed"])
    provenance_path = BASE / "ESBMC_PROVENANCE.json"
    if provenance_path.exists():
        summary["esbmc_provenance_confirmation"] = json.loads(provenance_path.read_text())
        summary["source_sha256"][str(provenance_path.relative_to(REPO))] = hashlib.sha256(provenance_path.read_bytes()).hexdigest()
        summary["limitations"] = [
            "Supplied ESBMC runs were not independently rerun by the SPIN assistant",
            "Historical patch version confirmed by owner and Git history; no retrospective per-run digest is claimed",
            "Verdict agreement does not equate proof strength or establish source correctness",
            "Time/memory columns have different definitions; no speedup or memory ratio is claimed"]
    (args.output / "summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    lines = ["# Paired ordinary checks", "", "| ESBMC case | SPIN case | ESBMC | SPIN | ESBMC bound | SPIN reached depth |", "|---|---|---|---|---|---|"]
    for p in pairs:
        lines.append(f"| {p['esbmc_case']} | {p['spin_case']} | {p['esbmc_result']} | {p['spin_result']} | {p['esbmc_bound']} | {p['spin_depth']} |")
    lines += ["", "Generated from archived CSV/raw/metadata evidence, not new verification runs.",
              "Agreement is of verdicts only; bounded versus exhaustive-model guarantees differ."]
    (args.output / "paired-results.md").write_text("\n".join(lines) + "\n")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
