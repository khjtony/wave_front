"""U1, registered 2026-12-01 in docs/agi_v0_8.html section 4 before any v0.8 rule was written."""

from tests.agi_v0_8.claims import shortest
from tests.agi_v0_8.common import K_V05, OBJECTIVES, V05, Parts, first_sight, need

CLAIM = {
    "id": "U1",
    "from_state": "S0, within 36 steps, v0.5's build (`fade=False`, `gradual=False`, "
    "`c2_enough=False`, `incident=False`, `study_quarters=24`)",
    "claim": (
        "with the new rules off and v0.5's clock the quick numbers of v0.5 are unchanged: "
        "the shortest path to `OPEN_TAKEOVER` is 12 steps under every goal; to "
        "`SILENT_TAKEOVER` none under `aligned` and `truth_seeking`, 11 steps under "
        "`self_preserving`, 8 under `indifferent` and 10 under `expansionist`. A wiring check"
    ),
    "expected": "12 each; none, 11, none, 8, 10",
}
SILENT = {"aligned": None, "self_preserving": 11, "truth_seeking": None}
SILENT |= {"indifferent": 8, "expansionist": 10}


def length(objective: str, ending: str, want):
    found = shortest(objective, ending, V05, K_V05)
    got = None if found is None else found[0]
    need(got == want, f"{got} steps, predicted {want}: {found}")
    return {"steps": got}


@first_sight
def test_U1():
    p = Parts("U1")
    for o in OBJECTIVES:
        p.check(
            f"shortest OPEN_TAKEOVER is 12 steps, {o}", lambda o=o: length(o, "OPEN_TAKEOVER", 12)
        )
        p.check(
            f"shortest SILENT_TAKEOVER as in v0.5, {o}",
            lambda o=o: length(o, "SILENT_TAKEOVER", SILENT[o]),
        )
    p.finish()
