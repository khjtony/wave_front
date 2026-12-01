"""T4, registered 2026-11-30 in docs/agi_v0_7.html section 6 before it was run."""

from tests.agi_v0_7.common import LOSS, Parts, first_sight, need
from tests.agi_v0_7.today import endings

CLAIM = {
    "id": "T4",
    "from_state": "today's state, the effort rule with factor 3, 10,000 sampled paths under "
    "each prior profile, with one government action made one point cheaper or one point "
    "dearer",
    "claim": (
        "the leverage of each government action. Reported, for each of thirteen actions: "
        "the likelihood of losing control by the end of 2032 with the action one point "
        "cheaper (three times likelier to be chosen) and one point dearer, and the "
        "difference, which is its leverage. Predicted: restricting service "
        "(`restrict_hosting`) has the largest leverage toward keeping control under both "
        "profiles, because the open-weight AI takeover is the largest loss ending. A "
        "sensitivity of a likelihood, not a guarantee: whether governments can prevent an "
        "ending is the question of T5"
    ),
    "expected": "restrict_hosting lowers the loss of control the most when made cheaper",
}
ACTIONS = ("idle", "regulate_up", "deregulate", "restrict_hosting", "fund_oversight")
ACTIONS += ("pause_mandate", "nationalize", "propose_treaty", "reclaim_a", "reclaim_o")
ACTIONS += ("shutdown_attempt", "grant_autonomy", "grant_rights")


def loss(profile: str, shift: tuple = ()) -> float:
    return sum(endings(profile, 3.0, (), shift).get(name, [0, 0, 0])[-1] for name in LOSS)


def leverage(profile: str) -> dict:
    rows = {}
    for name in ACTIONS:
        cheaper, dearer = loss(profile, ((name, -1),)), loss(profile, ((name, 1),))
        rows[name] = {"cheaper": cheaper, "dearer": dearer, "leverage": dearer - cheaper}
    return {"today": loss(profile), "actions": rows}


def largest(profile: str):
    rows = leverage(profile)["actions"]
    best = max(rows, key=lambda n: rows[n]["leverage"])
    need(best == "restrict_hosting", f"the largest leverage is {best}: {rows[best]}")
    return rows[best]


@first_sight
def test_T4():
    p = Parts("T4")
    for q in ("optimistic", "pessimistic"):
        p.report(f"leverage of each government action, {q}", lambda q=q: leverage(q))
        p.check(f"restricting service has the largest leverage, {q}", lambda q=q: largest(q))
    p.finish()
