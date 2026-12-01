"""T5, registered 2026-11-30 in docs/agi_v0_7.html section 6 before it was run."""

import os

from tests.agi_v0_7.common import DEFAULT, MOVED, TODAY, Parts, first_sight, need

CLAIM = {
    "id": "T5",
    "from_state": "today's state, the small variant (no open-weight AI system), the "
    "frontier AI system aligned",
    "claim": (
        "the guarantee zones from today, where they can be computed. Today is outside the "
        "zone in which governments alone can keep control whatever everyone else does "
        "(`⟨⟨H⟩⟩□balance_control`), and inside the zone in which governments and the "
        "companies together can (`⟨⟨H, L⟩⟩□balance_control`), as S0 was in v0.4's small "
        "variant. Whether either zone can be computed on 48 steps is part of what is "
        "learned; a zone over the memory or time cap is reported as not computed. The "
        "registered build with both AI systems is not attempted: its zones did not fit in "
        "84 GB in v0.4"
    ),
    "expected": "outside; inside",
}
SMALL = {**DEFAULT, "open_system": False}
RUN = os.environ.get("WF_V07_KERNELS") == "1"


def reading(coalition, want):
    from tests.agi_v0_7.kernels import membership

    levels = {**MOVED, "tick": str(TODAY), "fair_progress_c2": str(TODAY)}
    found = membership(SMALL, coalition, "balance_control", only=("aligned",), **levels)
    need(found["inside"]["aligned"] is want, found)
    return found


@first_sight
def test_T5():
    p = Parts("T5")
    if not RUN:
        p.skip("the two zones", "kernel parts: run with WF_V07_KERNELS=1")
    else:
        p.check(
            "governments alone keep control from today: outside", lambda: reading(("H",), False)
        )
        p.check(
            "governments with companies keep control from today: inside",
            lambda: reading(("H", "L"), True),
        )
    p.finish()
