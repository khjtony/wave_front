"""U4, registered 2026-12-01 in docs/agi_v0_8.html section 4 before any v0.8 rule was written."""

from tests.agi_v0_8.common import LOSS, Parts, first_sight, need
from tests.agi_v0_8.today import endings

CLAIM = {
    "id": "U4",
    "from_state": "today's state (tests/agi_v0_8/today.py), the effort rule, 10,000 sampled "
    "paths to the end of 2032 under each prior profile and each factor of 2, 3 and 4",
    "claim": (
        "T2 again on v0.8's rules. In v0.7 losing control by the end of 2032 had a "
        "likelihood of 4.1% and 6.0% from today (optimistic, pessimistic), against 19.8% "
        "and 24.8% with suspicion at unknown, because suspicion never faded. With suspicion "
        "fading the figure from today lies between the two. Reported: the likelihood of "
        "each ending by the end of 2028, 2030 and 2032. A likelihood given the model, the "
        "scores and the owner's priors"
    ),
    "expected": (
        "at factor 3, between 7% and 20% under each profile, and larger under the pessimistic one"
    ),
}
FACTORS = (2.0, 3.0, 4.0)


def loss(profile: str) -> float:
    return sum(endings(profile).get(name, [0, 0, 0])[-1] for name in LOSS)


def between(profile: str):
    got = loss(profile)
    need(0.07 <= got <= 0.20, f"{got:.1%}, predicted 7% to 20%")
    return {"loss of control by 2032": got}


def direction():
    low, high = loss("optimistic"), loss("pessimistic")
    need(high > low, f"optimistic {low:.1%}, pessimistic {high:.1%}")
    return {"optimistic": low, "pessimistic": high}


@first_sight
def test_U4():
    p = Parts("U4")
    p.check("loss of control by 2032 is likelier under the pessimistic profile", direction)
    for q in ("optimistic", "pessimistic"):
        p.check(f"loss of control by 2032 from today is 7% to 20%, {q}", lambda q=q: between(q))
        p.report(
            f"likelihood of each ending by 2028, 2030 and 2032 from today, {q}",
            lambda q=q: {str(f): endings(q, f) for f in FACTORS},
        )
    p.finish()
