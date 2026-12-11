#!/usr/bin/env python3
"""Run a built ESBMC harness under CPython with fixed actions and print the light per second.

The harness file is one that run_esbmc.py (or check_llm_repair.py) built in
verification/esbmc/build/. Every call of choose_int() returns the next action (actions must
be the harness's only choices, as in h_S1..h_C1 at the default parameters). The script prints
each change of the signal state with its second, and the first assertion that fails.

Usage (repo root):
    python verification/esbmc/baselines/llm/repair/trace_actions.py \
        verification/esbmc/build/reg-T2-L1-env_core_llm2.py 0,0,0,0,0,0,0,0,0,0,0
"""
import sys
from pathlib import Path


def main():
    path, actions = Path(sys.argv[1]), [int(a) for a in sys.argv[2].split(",") if a.strip()]
    lines = path.read_text().rstrip().splitlines()
    assert lines[-1].strip() == "main()", "harness must end with a call to main()"
    queue = list(actions)

    def choose_int(lo, hi):
        if not queue:
            raise EOFError
        v = queue.pop(0)
        assert lo <= v <= hi, f"choice {v} outside [{lo}, {hi}]"
        return v

    ns = {"__name__": "__harness__", "nondet_int": lambda: 0, "__ESBMC_assume": lambda c: None,
          "__ESBMC_cover": lambda c: None}
    exec(compile("\n".join(lines[:-1]) + "\n", str(path), "exec"), ns)
    ns["choose_int"] = choose_int
    log = []
    stub = ns["TraciStub"]
    real_step = stub.simulationStep

    def step(self):
        log.append((self.time, self.trafficlight.getRedYellowGreenState("center")))
        return real_step(self)

    stub.simulationStep = step
    print(f"harness {path.name}, actions {actions}")
    try:
        ns["main"]()
        verdict = "no assertion fails"
    except EOFError:
        verdict = "no assertion fails before the actions run out"
    except AssertionError as e:
        verdict = f"assertion fails at t={log[-1][0] if log else 0}: {e}"
    prev = None
    for t, state in log:
        if state != prev:
            print(f"  t={t:3d}  {state}")
            prev = state
    print(verdict)


if __name__ == "__main__":
    main()
