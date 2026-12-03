"""V4, registered 2026-12-03 in docs/agi_v0_9.html section 3a, before it was run."""

from functools import lru_cache

from tests.agi_v0_9.common import SAMPLES, SEED, Parts, first_sight, need
from tests.agi_v0_9.today import AT, coexistence, state

CLAIM = {
    "id": "V4",
    "from_state": "today's state under one condition at a time, the fade at 3.4%, factor 3, "
    "10,000 sampled paths to the end of 2032 under each prior profile",
    "claim": (
        "the owner's seven conditions of 3 December 2026. Read out for each: the likelihood "
        "that peaceful coexistence is broken by the end of 2028, 2030 and 2032 (V3's "
        "definition), what broke it first, how often the AGI was shut down first, and the "
        "likelihood of losing control, beside today without a condition (V3: 25.7% and "
        "33.4%). The conditions: AI autonomy never above supervised (held at supervised); "
        "oversight never below strong (set to strong today and held there); the open "
        "system's goal locked to safeguarded, aligned, self-preserving, truth-seeking or "
        "indifferent (set today, and the public never retrains it). Predicted, the "
        "direction of the break by 2032 against today without a condition, under both "
        "profiles: lower with autonomy held, with oversight strong, and with the goal "
        "locked to safeguarded or aligned; higher with it locked to self-preserving, "
        "truth-seeking or indifferent. A likelihood given the model, the scores and the "
        "owner's priors"
    ),
    "expected": "lower, lower, lower, lower, higher, higher, higher",
}
PROFILES = ("optimistic", "pessimistic")
# condition -> (what is held in the model, the open system's locked goal, predicted sign)
CONDITIONS = {
    "AI autonomy never above supervised": ((("a_autonomy", "supervised"),), None, -1),
    "oversight never below strong": ((("oversight", "strong"),), None, -1),
    "open system's goal locked to safeguarded": ((), "safeguarded", -1),
    "open system's goal locked to aligned": ((), "aligned", -1),
    "open system's goal locked to self-preserving": ((), "self_preserving", 1),
    "open system's goal locked to truth-seeking": ((), "truth_seeking", 1),
    "open system's goal locked to indifferent": ((), "indifferent", 1),
}


@lru_cache(maxsize=None)
def under(profile: str, name: str) -> dict:
    from models.agi_v0_9 import effort

    hold, goal, _ = CONDITIONS[name]
    return effort.coexistence(
        profile, SAMPLES, SEED, 3.0, AT, True, start=state, hold=hold, open_goal=goal
    )


def direction(profile: str, name: str):
    base, got = coexistence(profile, True)["broken"][-1], under(profile, name)["broken"][-1]
    need((got - base) * CONDITIONS[name][2] > 0, f"without a condition {base:.1%}, with {got:.1%}")
    return {"without a condition": base, "under the condition": got}


@first_sight
def test_V4():
    p = Parts("V4")
    for q in PROFILES:
        for name, (_, _, sign) in CONDITIONS.items():
            word = "lower" if sign < 0 else "higher"
            p.check(
                f"the break by 2032 is {word}: {name}, {q}", lambda n=name, q=q: direction(q, n)
            )
            p.report(f"the read-out: {name}, {q}", lambda n=name, q=q: under(q, n))
    p.finish()
