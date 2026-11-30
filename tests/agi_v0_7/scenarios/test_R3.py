"""R3, registered 2026-11-30 in docs/agi_v0_7.html section 4 before any v0.7 rule was written."""

from functools import lru_cache

from tests.agi_v0_7.common import MOVED, S0, SAMPLES, SEED, TODAY, Parts, first_sight, need

CLAIM = {
    "id": "R3",
    "from_state": "S0 (January 2025), the registered build, the effort rule with factor 3, "
    "10,000 sampled paths of 11 steps under each prior profile",
    "claim": (
        "Z3 again on v0.7's rules: today is not rare under the effort rule. (a) Each of the "
        "four levels the reading moved has moved from its S0 level at step 11 on at least "
        "20% of the sampled paths. (b) None of the other fifteen has moved on more than 80% "
        "of them. No score, factor or chance likelihood differs from v0.6"
    ),
    "expected": (
        "(a) holds for `dependence` and `belief_H`; `trust` and `a_known` stay between 17% "
        "and 24%, at the threshold, as in Z3 (the agent incident is unchanged). (b) holds "
        "for fourteen: `a_autonomy` falls to 60% to 79%, `oversight` to 40% to 65%, "
        "`compute` to 35% to 60%, `energy_slack` under 80%. (b) does not hold for `opinion`, "
        "about 82% as in Z3: lobbying is unchanged (the owner, 30 November 2026)"
    ),
}
PROFILES = ("optimistic", "pessimistic")
BANDS = {"trust": (0.17, 0.24), "a_known": (0.17, 0.24), "a_autonomy": (0.60, 0.79)}
BANDS |= {"oversight": (0.40, 0.65), "compute": (0.35, 0.60)}


@lru_cache(maxsize=None)
def shares(profile: str) -> dict:
    from models.agi_v0_7 import effort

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
def test_R3():
    p = Parts("R3")
    for profile in PROFILES:
        for name in MOVED:
            if name in BANDS:
                p.report(
                    f"(a) {name}: at least 20% of paths, {profile}",
                    lambda n=name, q=profile: shares(q)[n] >= 0.20,
                )
            else:
                p.check(
                    f"(a) {name} moved on at least 20% of paths, {profile}",
                    lambda n=name, q=profile: moved(q, n),
                )
        for name in S0:
            if name not in MOVED:
                over = name == "opinion"
                word = "more than" if over else "at most"
                p.check(
                    f"(b) {name} moved on {word} 80% of paths, {profile}",
                    lambda n=name, q=profile, o=over: unmoved(q, n, o),
                )
        for name in BANDS:
            p.check(
                f"{name} moved within the predicted band, {profile}",
                lambda n=name, q=profile: band(q, n),
            )
    p.finish()
