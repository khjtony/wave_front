"""V1, registered 2026-12-03 in docs/agi_v0_9.html section 3, before v0.9's effort module."""

from functools import lru_cache

from tests.agi_v0_9.common import MOVED, S0, SAMPLES, SEED, TODAY, Parts, first_sight, need

CLAIM = {
    "id": "V1",
    "from_state": "S0 (January 2025), v0.8's rules, the effort rule with factor 3 and the "
    "fade at 3.4%, 10,000 sampled paths of 11 steps under each prior profile",
    "claim": (
        "the replay with the fade the owner adopted on 3 December 2026: (a) each of the four "
        "levels the reading moved has moved from its S0 level at step 11 on at least 20% of "
        "the sampled paths; (b) none of the other fifteen has moved on more than 80% of "
        "them. The evidence study already ran this exploratorily with the fade at 3.41% "
        "(20.0% and 21.1% for suspicion), so the prediction is informed by it"
    ),
    "expected": (
        "(a) holds for `dependence`, `belief_H` and `trust`; `a_known` is between 19% and "
        "22%, at the threshold. (b) holds for fourteen and fails for `opinion`, as in v0.7 "
        "and v0.8"
    ),
}
PROFILES = ("optimistic", "pessimistic")
BANDS = {"a_known": (0.19, 0.22)}


@lru_cache(maxsize=None)
def shares(profile: str) -> dict:
    from models.agi_v0_9 import effort

    return effort.replay(profile, samples=SAMPLES, seed=SEED, steps=TODAY)


def moved(profile: str, name: str):
    share = shares(profile)[name]
    need(share >= 0.20, f"{name} moved on {share:.1%} of paths, predicted at least 20%")
    return {"share": share}


def unmoved(profile: str, name: str, predicted_over: bool):
    share = shares(profile)[name]
    need((share > 0.80) == predicted_over, f"{name} moved on {share:.1%} of paths")
    return {"share": share}


def band(profile: str, name: str):
    share, (low, high) = shares(profile)[name], BANDS[name]
    need(low <= share <= high, f"{name} moved on {share:.1%}, predicted {low:.0%} to {high:.0%}")
    return {"share": share, "at least 20%": share >= 0.20}


@first_sight
def test_V1():
    p = Parts("V1")
    for q in PROFILES:
        for name in MOVED:
            if name in BANDS:
                p.check(
                    f"{name} moved within the predicted band, {q}",
                    lambda n=name, q=q: band(q, n),
                )
            else:
                p.check(
                    f"(a) {name} moved on at least 20% of paths, {q}",
                    lambda n=name, q=q: moved(q, n),
                )
        for name in S0:
            if name not in MOVED:
                over = name == "opinion"
                word = "more than" if over else "at most"
                p.check(
                    f"(b) {name} moved on {word} 80% of paths, {q}",
                    lambda n=name, q=q, o=over: unmoved(q, n, o),
                )
    p.finish()
