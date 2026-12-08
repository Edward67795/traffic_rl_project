# h_G2_param_probe.py -- the check of h_G2_param.py (G2 for every configuration in range),
# written so that it is sound for any model, including one whose constructor cannot raise
# (v0, or an LLM repair without parameter checks). A configuration the constructor rejects
# (ValueError) is not a violation.
# Homebrew ESBMC 8.6.0 leaves an object's fields unconstrained after the try that built it
# when the constructor cannot raise (see results/raw/P1-v0-try-quirk.txt). So the
# configuration is checked on a throw-away probe, and the env is built outside try.
K: int = 20
D_LO: int = 1
D_HI: int = 20               # wider than MAX_HI, so delta_time > max_green is explored
MIN_LO: int = 0
MIN_HI: int = 12
MAX_LO: int = 5
MAX_HI: int = 16


def accepts(d: int, y: int, mn: int, mx: int, n: int) -> bool:
    try:
        probe: SumoTrafficEnvCore = SumoTrafficEnvCore(d, y, mn, mx, n)
    except ValueError:
        return False     # the constructor rejects this configuration
    return True


def main() -> None:
    d: int = choose_int(D_LO, D_HI)
    mn: int = choose_int(MIN_LO, MIN_HI)
    mx: int = choose_int(MAX_LO, MAX_HI)
    y: int = 3
    ok: bool = accepts(d, y, mn, mx, 3600)
    if not ok:
        return
    env: SumoTrafficEnvCore = SumoTrafficEnvCore(d, y, mn, mx, 3600)
    env.reset()
    k: int = 0
    while k < K:
        a: int = choose_action(False)
        env.step(a)
        assert env.phase_duration <= env.max_green, "G2: phase_duration exceeds max_green"
        k = k + 1


main()
