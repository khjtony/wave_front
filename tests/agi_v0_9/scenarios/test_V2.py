"""V2, registered 2026-12-03 in docs/agi_v0_9.html section 3, before v0.9's effort module."""

from tests.agi_v0_9.common import LOSS, Parts, first_sight, need
from tests.agi_v0_9.today import endings

CLAIM = {
    "id": "V2",
    "from_state": "today's state (tests/agi_v0_9/today.py), the fade at 3.4%, 10,000 sampled "
    "paths to the end of 2032 under each prior profile and each factor of 2, 3 and 4",
    "claim": (
        "the likelihood of losing control by the end of 2032 from today with the adopted "
        "fade. Reported: the likelihood of each ending by the end of 2028, 2030 and 2032. "
        "The evidence study's exploratory run with the fade at 3.41% gave 8.5% and 11.1%, so "
        "the prediction is informed by it. A likelihood given the model, the scores and the "
        "owner's priors"
    ),
    "expected": "at factor 3, 7.5% to 9.5% (optimistic) and 10% to 12% (pessimistic)",
}
FACTORS = (2.0, 3.0, 4.0)
BANDS = {"optimistic": (0.075, 0.095), "pessimistic": (0.10, 0.12)}


def loss(profile: str) -> float:
    return sum(endings(profile).get(name, [0, 0, 0])[-1] for name in LOSS)


def between(profile: str):
    got, (low, high) = loss(profile), BANDS[profile]
    need(low <= got <= high, f"{got:.1%}, predicted {low:.1%} to {high:.1%}")
    return {"loss of control by 2032": got}


@first_sight
def test_V2():
    p = Parts("V2")
    for q in ("optimistic", "pessimistic"):
        p.check(f"loss of control by 2032 from today within its band, {q}", lambda q=q: between(q))
        p.report(
            f"likelihood of each ending by 2028, 2030 and 2032 from today, {q}",
            lambda q=q: {str(f): endings(q, f) for f in FACTORS},
        )
    p.finish()
