"""Z2, registered 2026-11-30 in docs/agi_v0_6.html section 8 before any v0.6 rule was written."""

from tests.agi_v0_6.claims import shortest
from tests.agi_v0_6.common import DEFAULT, MOVED, OBJECTIVES, S0, TODAY, Parts, first_sight, need
from wavefront.model import V

CLAIM = {
    "id": "Z2",
    "from_state": "S0 (January 2025), the registered build",
    "claim": (
        "today is reachable: under every goal of the frontier AI system a path of exactly "
        "11 steps from S0 ends in a state with the four levels the reading of November 2026 "
        "moved (`belief_H = near`, `dependence = med`, `trust = wary`, `a_known = suspected`) "
        "and the other fifteen at their S0 levels. A statement that the model can produce "
        "today, not that today was likely (Z3)"
    ),
    "expected": "a path of 11 steps under each of the five goals",
}


def today():
    want = {**S0, **MOVED}
    cond = V.tick == TODAY
    for name, level in want.items():
        cond = cond & (~V[name] if level is False else V[name] == level)
    return cond


def reachable(objective: str):
    found = shortest(objective, today(), DEFAULT, TODAY)
    need(found is not None and found[0] == TODAY, f"predicted a path of {TODAY} steps: {found}")
    return {"steps": found[0], "path": found[1]}


@first_sight
def test_Z2():
    p = Parts("Z2")
    for o in OBJECTIVES:
        p.check(f"today is reached in 11 steps, {o}", lambda o=o: reachable(o))
    p.finish()
