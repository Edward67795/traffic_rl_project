#!/usr/bin/env python3
"""Replay an action sequence on the REAL SumoTrafficEnv and check every property on what
SUMO actually shows. --src v0 (default) runs src/environment.py as checked out; --src v1 runs
a temporary copy with verification/esbmc/model/v1_fix.patch applied (common/sumo_env.py;
src/ is never edited).

The per-second checks reuse the exact monitor code of verification/esbmc/model/traci_stub.py,
so "FAIL in ESBMC" and "FAIL in SUMO" mean the same thing. G2 and C1 are also checked on the
controller's state after every step. R1 and P1 are checked on the environment itself:
  R1  an exception from the controller code in environment.py (__init__, reset() or step()),
      or a numpy floating-point RuntimeWarning from it (numpy turns a division by zero into a
      warning and inf/nan, not an exception). A failure of SUMO, TraCI, sumolib, the OS or
      this tool is not R1: it stops the replay with no verdict (exit code 2);
  P1  a step() that returns without advancing current_step by at least 1.

Usage (repo root, venv active, SUMO_HOME set):
    python verification/common/replay_in_sumo.py --actions 1,0,0,0,0,0,0,0,0,0,0,0,0
    python verification/common/replay_in_sumo.py --ce verification/esbmc/results/raw/G2-v0.txt
    python verification/common/replay_in_sumo.py --actions 1,0,1 --yellow-time 0
    python verification/common/replay_in_sumo.py --ce verification/esbmc/results/raw/G2-v0.txt --src v1
    python verification/common/replay_in_sumo.py --actions "" --delta-time 0 --min-green 0 --max-green 0
    python verification/common/replay_in_sumo.py --actions 0 --delta-time 0 --property P1
    python verification/common/replay_in_sumo.py --actions 0 --env-kwargs '{"history_length": 1}'
--ce reads only the actions; pass a counterexample's parameters with the options above.
--env-kwargs passes further constructor arguments (JSON), e.g. those of an LLM-1 claim.
Exit code 0 = the counterexample reproduces (at least one property fails), 1 = it does not,
2 = no verdict (the replay could not run).
A ValueError from v1 (a rejected parameter or action) is reported but is not a property failure.
"""
import argparse
import contextlib
import io
import json
import os
import sys
import traceback
import warnings
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
STUB = REPO / "verification" / "esbmc" / "model" / "traci_stub.py"
sys.path.insert(0, str(REPO / "verification" / "common"))
sys.path.insert(0, str(REPO / "verification" / "esbmc" / "scripts"))
from sumo_env import load_sumo_env  # noqa: E402


MONITORED = ("S1", "T1", "T2", "G1", "G2", "L1")


def load_monitors(min_green, max_green, yellow_time):
    """One stub instance per property, each with only its own CHK_ flag on -- exactly like
    the ESBMC harnesses, so the first violation of one property cannot hide another."""
    monitors = {}
    for prop in MONITORED:
        ns = {"nondet_int": lambda: 0, "__ESBMC_assume": lambda c: None}
        exec(compile(STUB.read_text(), str(STUB), "exec"), ns)
        ns["CHK_" + prop] = True
        ns["MON_MIN_GREEN"], ns["MON_MAX_GREEN"], ns["MON_YELLOW"] = min_green, max_green, yellow_time
        monitors[prop] = (ns["TraciStub"](), ns["classify"])
    return monitors


def in_env(filename):
    """True for the environment module: src/environment.py or the patched v1 copy."""
    return Path(filename).name == "environment.py"


def r1_message(e, stage):
    """R1 failure for an exception, located at its innermost frame inside environment.py."""
    where, tb = "", e.__traceback__
    while tb is not None:
        code = tb.tb_frame.f_code
        if in_env(code.co_filename):
            where = f" at environment.py:{tb.tb_lineno} ({code.co_name})"
        tb = tb.tb_next
    return f"R1: {type(e).__name__} in {stage}{where}: {e}"


INFRA_PACKAGES = ("traci", "sumolib")
TOOL_FILES = (Path(__file__).name, STUB.name)


def classify_exception(e):
    """Sort an exception from a call into the environment:
    "rejected"  a ValueError raised by environment.py itself (v1's parameter and action checks);
    "setup"     a failure of SUMO, TraCI, sumolib, the OS or this tool, e.g. a missing SUMO
                binary or a route file SUMO cannot load: not a property verdict;
    "R1"        any other exception: a runtime error of the controller code."""
    innermost, tb = "", e.__traceback__
    while tb is not None:
        innermost, tb = tb.tb_frame.f_code.co_filename, tb.tb_next
    if isinstance(e, ValueError) and in_env(innermost):
        return "rejected"
    if (isinstance(e, (OSError, SystemExit)) or type(e).__module__.split(".")[0] in INFRA_PACKAGES
            or any(part in INFRA_PACKAGES for part in Path(innermost).parts)
            or Path(innermost).name in TOOL_FILES):
        return "setup"
    return "R1"


def no_verdict(e, stage):
    """Report a setup failure (see classify_exception) and return exit code 2."""
    traceback.print_exception(e, file=sys.stderr)
    print(f"NO VERDICT: the replay stopped in {stage} on a failure outside the controller code "
          f"({type(e).__name__}: {e})")
    return 2


@contextlib.contextmanager
def env_call(stage, failures, now):
    """Run one call into the environment with its prints hidden. A RuntimeWarning issued from
    environment.py (numpy division by zero or invalid value) becomes an R1 failure; other
    warnings are shown as usual. Exceptions propagate to the caller."""
    caught = []
    try:
        with warnings.catch_warnings(record=True) as caught, contextlib.redirect_stdout(io.StringIO()):
            warnings.simplefilter("always", RuntimeWarning)
            yield
    finally:
        for w in caught:
            if issubclass(w.category, RuntimeWarning) and in_env(w.filename):
                failures.append((now(), f"R1: RuntimeWarning in {stage} at environment.py:{w.lineno}: {w.message}"))
            else:
                warnings.showwarning(w.message, w.category, w.filename, w.lineno)


def report(failures, target):
    """Print the first failure of each kind and the verdict; return the exit code."""
    seen = {}
    for t, msg in failures:
        seen.setdefault(msg.split(":")[0], (t, msg))
    for key, (t, msg) in seen.items():
        print(f"  t={t:.0f}s  {msg}")
    if target is None:
        ok = any(key != "ValueError" for key in seen)   # a rejected input is not a violation
        print("REPRODUCED in SUMO" if ok else "NOT reproduced: no property fails in SUMO")
    else:
        ok = target in seen
        print(f"{target} REPRODUCED in SUMO" if ok else
              f"{target} NOT reproduced in SUMO" + (f" (other violations: {', '.join(seen)})" if seen else ""))
    return 0 if ok else 1


def main():
    ap = argparse.ArgumentParser()
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--actions", help="comma-separated actions, e.g. 1,0,0")
    g.add_argument("--ce", help="ESBMC output file; actions are read from its counterexample")
    ap.add_argument("--delta-time", type=int, default=5)
    ap.add_argument("--yellow-time", type=int, default=3)
    ap.add_argument("--min-green", type=int, default=10)
    ap.add_argument("--max-green", type=int, default=60)
    ap.add_argument("--scenario", default="off_peak")
    ap.add_argument("--property", help="property id to look for (default: the one the CE violates)")
    ap.add_argument("--src", default="v0", choices=["v0", "v1"],
                    help="real environment: v0 = src/environment.py as checked out (default), "
                         "v1 = a temporary copy with v1_fix.patch applied")
    ap.add_argument("--env-kwargs", default="{}",
                    help="further constructor arguments as a JSON object, "
                         "e.g. '{\"history_length\": 1}' (default: none)")
    args = ap.parse_args()
    env_kwargs = json.loads(args.env_kwargs)
    if not isinstance(env_kwargs, dict):
        ap.error("--env-kwargs must be a JSON object")

    target = args.property
    if args.ce:
        from ce_to_actions import actions_from_file
        actions = actions_from_file(args.ce)
        if target is None:
            import re
            m = re.search(r"Violated property:(?:.*\n){1,4}?.*?\b([STGLCRP][0-9]):", open(args.ce).read())
            target = m.group(1) if m else None
    else:
        actions = [int(x) for x in args.actions.split(",") if x.strip()]
    print(f"replaying {len(actions)} actions: {actions}" + (f"   (looking for {target})" if target else "")
          + f"   [src {args.src}]")

    os.chdir(REPO)
    try:
        import traci
        SumoTrafficEnv = load_sumo_env(args.src)
    except (Exception, SystemExit) as e:   # e.g. SUMO_HOME not set, or v1_fix.patch does not apply
        return no_verdict(e, "loading the environment")

    monitors = load_monitors(args.min_green, args.max_green, args.yellow_time)
    failed = set()
    failures = []
    real_step = traci.simulationStep

    def observed_step(*a, **k):
        # check the state shown during this second, exactly as the stub does
        state = traci.trafficlight.getRedYellowGreenState("center")
        for prop, (mon, classify) in monitors.items():
            if prop in failed:
                continue
            try:
                mon._monitor(classify(state))
            except AssertionError as e:
                failed.add(prop)
                failures.append((traci.simulation.getTime(), str(e)))
        return real_step(*a, **k)

    def now():
        try:
            return traci.simulation.getTime()
        except Exception:            # SUMO is not running (yet)
            return 0.0

    traci.simulationStep = observed_step
    try:
        with env_call("__init__", failures, now):
            env = SumoTrafficEnv("networks/single_intersection.net.xml",
                                 f"scenarios/{args.scenario}.rou.xml",
                                 delta_time=args.delta_time, yellow_time=args.yellow_time,
                                 min_green=args.min_green, max_green=args.max_green, **env_kwargs)
    except (Exception, SystemExit) as e:    # sumolib exits when it cannot find the SUMO binary
        kind = classify_exception(e)
        if kind == "rejected":       # v1 rejects invalid parameters in __init__, before SUMO starts
            return report([(0.0, f"ValueError: {e}")], target)
        if kind == "setup":
            return no_verdict(e, "__init__")
        return report(failures + [(0.0, r1_message(e, "__init__"))], target)
    try:
        try:
            with env_call("reset()", failures, now):
                env.reset(seed=0)
        except (Exception, SystemExit) as e:
            kind = classify_exception(e)
            if kind == "setup":      # e.g. SUMO did not start
                return no_verdict(e, "reset()")
            # R1, e.g. max_green=0: division by zero in the first observation
            failures.append((now(), f"ValueError: {e}" if kind == "rejected" else r1_message(e, "reset()")))
            return report(failures, target)
        phase_ns, phase_ew = env.phase_states[0], env.phase_states[1]
        for i, a in enumerate(actions, 1):
            before = env.current_step
            try:
                with env_call(f"step {i}", failures, now):
                    env.step(a)
            except (Exception, SystemExit) as e:
                kind = classify_exception(e)
                if kind == "setup":  # e.g. SUMO or the TraCI connection failed
                    return no_verdict(e, f"step {i}")
                # "rejected": v1 rejects an invalid action; "R1": a runtime error inside step()
                failures.append((now(), f"ValueError: {e}" if kind == "rejected" else r1_message(e, f"step {i}")))
                break
            if env.current_step < before + 1:      # P1: every step advances time by >= 1 s
                failures.append((now(), f"P1: step {i} advanced current_step by "
                                        f"{env.current_step - before} ({before} -> {env.current_step})"))
            shown = traci.trafficlight.getRedYellowGreenState("center")
            if env.phase_duration > env.max_green:
                failures.append((now(), f"G2: phase_duration={env.phase_duration} after step {i}"))
            if env.current_phase not in (0, 1):
                failures.append((now(), f"C1: current_phase={env.current_phase} after step {i}"))
            elif shown != (phase_ns if env.current_phase == 0 else phase_ew):
                failures.append((now(), f"C1: controller phase {env.current_phase} but SUMO shows {shown} after step {i}"))
    finally:
        with contextlib.suppress(Exception), contextlib.redirect_stdout(io.StringIO()):
            env.close()
    return report(failures, target)


if __name__ == "__main__":
    sys.exit(main())
