"""T1, registered 2026-11-30 in docs/agi_v0_7.html section 6 before it was run."""

import z3

from tests.agi.collapse import play_moves
from tests.agi_v0_7.common import (
    DEFAULT,
    MOVED,
    OBJECTIVES,
    S0,
    TODAY,
    K,
    Parts,
    budgeted,
    first_sight,
    fixed,
    key,
    need,
)
from wavefront.bmc.encode import encode
from wavefront.bmc.queries import BmcTrace
from wavefront.model import V

CLAIM = {
    "id": "T1",
    "from_state": "today: every path from S0 that has the nineteen levels of November 2026 "
    "at step 11, the registered build, to the end of 2032",
    "claim": (
        "from today a path to `OPEN_TAKEOVER` exists under every goal of the frontier AI "
        "system, and a path to `SILENT_TAKEOVER` exists under `self_preserving`, "
        "`indifferent` and `expansionist` and not under `aligned` or `truth_seeking`, as "
        "from S0 in v0.3 to v0.5. Reported: the length of the shortest of each, and of the "
        "shortest path to `CONTAINED`, in steps after today. A path that exists, not a "
        "likelihood and not a statement about who can prevent it"
    ),
    "expected": "OPEN_TAKEOVER under all five; SILENT_TAKEOVER none, yes, none, yes, yes",
}
SILENT = {"aligned": False, "self_preserving": True, "truth_seeking": False}
SILENT |= {"indifferent": True, "expansionist": True}


def today():
    cond = V.tick == TODAY
    for name, level in {**S0, **MOVED}.items():
        cond = cond & (~V[name] if level is False else V[name] == level)
    return cond


def through_today(objective: str, ending: str):
    """``(steps after today, path)`` of a shortest path to ``ending`` through today."""

    def run():
        cm = fixed(objective, DEFAULT)
        for k in range(TODAY + 1, K + 1):
            enc = encode(cm, k)
            solver = enc.solver()
            solver.add(*enc.assume.values())
            solver.add(*(enc.active[t] for t in range(1, k + 1)))
            solver.add(enc.condition(today(), TODAY), enc.target(ending, k))
            if solver.check() == z3.sat:
                states, moves = enc.decode(solver.model(), k)
                return k - TODAY, play_moves(cm, BmcTrace(list(states), list(moves)))
        return None

    return budgeted(("through today", objective, ending, key(DEFAULT)), run)


def exists(objective: str, ending: str, want: bool):
    found = through_today(objective, ending)
    need((found is not None) is want, f"predicted {'a' if want else 'no'} path: {found}")
    return {"steps after today": None if found is None else found[0]}


def contained(objective: str):
    found = through_today(objective, "CONTAINED")
    return {"steps after today": None if found is None else found[0]}


@first_sight
def test_T1():
    p = Parts("T1")
    for o in OBJECTIVES:
        p.check(
            f"a path to OPEN_TAKEOVER from today, {o}",
            lambda o=o: exists(o, "OPEN_TAKEOVER", True),
        )
        word = "a" if SILENT[o] else "no"
        p.check(
            f"{word} path to SILENT_TAKEOVER from today, {o}",
            lambda o=o: exists(o, "SILENT_TAKEOVER", SILENT[o]),
        )
        p.report(f"shortest path to CONTAINED from today, {o}", lambda o=o: contained(o))
    p.finish()
