"""R4, registered 2026-11-30 in docs/agi_v0_7.html section 4 before any v0.7 rule was written."""

from functools import lru_cache

from tests.agi_v0_7.common import LOSS, SAMPLES, SEED, Parts, first_sight, need

CLAIM = {
    "id": "R4",
    "from_state": "S0 (January 2025), the registered build, the effort rule, 10,000 sampled "
    "paths of 48 steps under each prior profile and each factor of 2, 3 and 4",
    "claim": (
        "the prediction mode on v0.7's rules. Reported, without a prediction: the likelihood "
        "of each ending by the end of 2028, 2030 and 2032 (steps 24, 36 and 48) under both "
        "profiles, as the range over the factors 2, 3 and 4. Predicted, the direction "
        "only: at factor 3 the endings in which people lose control (`EXTINCTION`, "
        "`SILENT_TAKEOVER`, `OPEN_TAKEOVER`, `CROWDED_OUT`, `DISEMPOWERMENT`) are together "
        "more likely by the end of 2032 under the pessimistic profile than under the "
        "optimistic one. A likelihood given the model and the owner's priors, not a forecast"
    ),
    "expected": "the pessimistic profile's share is the larger at factor 3",
}
AT = (24, 36, 48)
FACTORS = (2.0, 3.0, 4.0)


@lru_cache(maxsize=None)
def endings(profile: str, factor: float) -> dict:
    from models.agi_v0_7 import effort

    return effort.endings(profile, samples=SAMPLES, seed=SEED, factor=factor, at=AT)


def loss(profile: str, factor: float) -> float:
    return sum(endings(profile, factor).get(name, [0, 0, 0])[-1] for name in LOSS)


def direction():
    low, high = loss("optimistic", 3.0), loss("pessimistic", 3.0)
    need(high > low, f"optimistic {low:.1%}, pessimistic {high:.1%}")
    return {"optimistic": low, "pessimistic": high}


def table(profile: str):
    return {str(f): endings(profile, f) for f in FACTORS}


@first_sight
def test_R4():
    p = Parts("R4")
    p.check("loss of control by 2032 is likelier under the pessimistic profile", direction)
    for profile in ("optimistic", "pessimistic"):
        p.report(
            f"likelihood of each ending by 2028, 2030 and 2032, {profile}",
            lambda q=profile: table(q),
        )
    p.finish()
