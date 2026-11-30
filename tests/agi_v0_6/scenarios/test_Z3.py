"""Z3, registered 2026-11-30 in docs/agi_v0_6.html section 8 before any v0.6 rule was written."""

from functools import lru_cache

from tests.agi_v0_6.common import MOVED, S0, SAMPLES, SEED, TODAY, Parts, first_sight, need

CLAIM = {
    "id": "Z3",
    "from_state": "S0 (January 2025), the registered build, the effort rule with factor 3, "
    "10,000 sampled paths of 11 steps under each prior profile",
    "claim": (
        "today is not rare under the effort rule. (a) Each of the four levels the reading "
        "moved has moved from its S0 level at step 11 on at least 20% of the sampled paths. "
        "(b) None of the other fifteen has moved on more than 80% of them. Thresholds: the "
        "owner, 30 November 2026. The first test of the effort rule's numbers against what "
        "happened; a part that fails is reported and no number is tuned"
    ),
    "expected": (
        "(a) holds for all four under both profiles. (b) does not hold for `compute`: "
        "scaling costs the companies nothing in the scores of record, so the model builds "
        "past c2 within 22 months on more than 80% of paths, while the reading by demand "
        "kept c2. (b) holds for the other fourteen"
    ),
}
PROFILES = ("optimistic", "pessimistic")


@lru_cache(maxsize=None)
def shares(profile: str) -> dict:
    from models.agi_v0_6 import effort

    return effort.replay(profile, samples=SAMPLES, seed=SEED, steps=TODAY)


def moved(profile: str, name: str):
    share = shares(profile)[name]
    need(share >= 0.20, f"{name} moved on {share:.1%} of paths, predicted at least 20%")
    return {"share": share}


def unmoved(profile: str, name: str, predicted_over: bool):
    share = shares(profile)[name]
    need((share > 0.80) == predicted_over, f"{name} moved on {share:.1%} of paths")
    return {"share": share}


@first_sight
def test_Z3():
    p = Parts("Z3")
    for profile in PROFILES:
        for name in MOVED:
            p.check(
                f"(a) {name} moved on at least 20% of paths, {profile}",
                lambda n=name, q=profile: moved(q, n),
            )
        for name in S0:
            if name not in MOVED:
                over = name == "compute"
                word = "more than" if over else "at most"
                p.check(
                    f"(b) {name} moved on {word} 80% of paths, {profile}",
                    lambda n=name, q=profile, o=over: unmoved(q, n, o),
                )
    p.finish()
