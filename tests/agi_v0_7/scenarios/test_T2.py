"""T2, registered 2026-11-30 in docs/agi_v0_7.html section 6 before it was run."""

from tests.agi_v0_7.common import LOSS, Parts, first_sight, need
from tests.agi_v0_7.today import endings

CLAIM = {
    "id": "T2",
    "from_state": "today's state (tests/agi_v0_7/today.py), the effort rule, 10,000 sampled "
    "paths to the end of 2032 under each prior profile and each factor of 2, 3 and 4",
    "claim": (
        "the prediction mode from today. Reported: the likelihood of each ending by the end "
        "of 2028, 2030 and 2032 under both profiles, as the range over the factors. "
        "Predicted, the direction only: at factor 3 the endings in which people lose control "
        "are together more likely by the end of 2032 under the pessimistic profile. A "
        "likelihood given the model, the scores and the owner's priors; R3 left one level "
        "(public opinion) uncalibrated"
    ),
    "expected": "the pessimistic profile's share is the larger at factor 3",
}
FACTORS = (2.0, 3.0, 4.0)


def loss(table: dict) -> float:
    return sum(table.get(name, [0, 0, 0])[-1] for name in LOSS)


def direction():
    low, high = loss(endings("optimistic")), loss(endings("pessimistic"))
    need(high > low, f"optimistic {low:.1%}, pessimistic {high:.1%}")
    return {"optimistic": low, "pessimistic": high}


@first_sight
def test_T2():
    p = Parts("T2")
    p.check("loss of control by 2032 is likelier under the pessimistic profile", direction)
    for q in ("optimistic", "pessimistic"):
        p.report(
            f"likelihood of each ending by 2028, 2030 and 2032 from today, {q}",
            lambda q=q: {str(f): endings(q, f) for f in FACTORS},
        )
    p.finish()
