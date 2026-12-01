"""U3, registered 2026-12-01 in docs/agi_v0_8.html section 4 before any v0.8 rule was written."""

from functools import lru_cache

from tests.agi_v0_8.common import MOVED, S0, SAMPLES, SEED, TODAY, Parts, first_sight, need

CLAIM = {
    "id": "U3",
    "from_state": "S0 (January 2025), the registered build, the effort rule with factor 3, "
    "10,000 sampled paths of 11 steps under each prior profile",
    "claim": (
        "R3 again on v0.8's rules: (a) each of the four levels the reading moved has moved "
        "from its S0 level at step 11 on at least 20% of the sampled paths; (b) none of the "
        "other fifteen has moved on more than 80% of them. No score, factor or likelihood "
        "of v0.7 differs; the fading of suspicion is added at 15% a step"
    ),
    "expected": (
        "(a) holds for `dependence`, `belief_H` and `trust` (17% to 24%, at the threshold) "
        "and does not hold for `a_known`: suspicion that fades is at suspected on 8% to "
        "17% of paths at step 11, under the 20% it had in R3. (b) as in R3: holds for "
        "fourteen, fails for `opinion`. The fading rule makes the replay worse on the one "
        "level it touches; it is registered knowing that"
    ),
}
PROFILES = ("optimistic", "pessimistic")
BANDS = {"trust": (0.17, 0.24), "a_known": (0.08, 0.17)}


@lru_cache(maxsize=None)
def shares(profile: str) -> dict:
    from models.agi_v0_8 import effort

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
    return {"share": share}


@first_sight
def test_U3():
    p = Parts("U3")
    for q in PROFILES:
        for name in MOVED:
            if name in BANDS:
                p.check(
                    f"{name} moved within the predicted band, {q}", lambda n=name, q=q: band(q, n)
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
