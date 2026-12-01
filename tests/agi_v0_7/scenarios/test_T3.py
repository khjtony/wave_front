"""T3, registered 2026-11-30 in docs/agi_v0_7.html section 6 before it was run."""

from tests.agi_v0_7.common import LOSS, Parts, first_sight, need
from tests.agi_v0_7.today import UNCERTAIN, endings

CLAIM = {
    "id": "T3",
    "from_state": "today's state with one uncertain reading switched to its runner-up level, "
    "the effort rule with factor 3, 10,000 sampled paths under each prior profile",
    "claim": (
        "how much the uncertain readings of November 2026 matter. Reported, for each of "
        "nine uncertain levels: the likelihood of losing control by the end of 2032 with "
        "that one level at its runner-up, beside today's. Predicted, three directions: it "
        "is higher with the frontier AI already an AGI (`cap = agi`) and with it already "
        "holding partial control (`a_control = partial`), and lower with regulation already "
        "mandatory (`regime = mandatory`), under both profiles. `o_mode` is left out: its "
        "runner-up is not a level of the model"
    ),
    "expected": "higher, higher, lower",
}
PREDICTED = {"cap": 1, "a_control": 1, "regime": -1}


def loss(profile: str, switch: tuple = ()) -> float:
    return sum(endings(profile, 3.0, switch).get(name, [0, 0, 0])[-1] for name in LOSS)


def compare(profile: str, name: str, sign: int):
    base, got = loss(profile), loss(profile, ((name, UNCERTAIN[name]),))
    need((got - base) * sign > 0, f"today {base:.1%}, with {name}={UNCERTAIN[name]} {got:.1%}")
    return {"today": base, "switched": got}


def both(profile: str, name: str):
    return {"today": loss(profile), "switched": loss(profile, ((name, UNCERTAIN[name]),))}


@first_sight
def test_T3():
    p = Parts("T3")
    for q in ("optimistic", "pessimistic"):
        for name, level in UNCERTAIN.items():
            part = f"loss of control by 2032 with {name}={level}, {q}"
            if name in PREDICTED:
                p.check(part, lambda n=name, q=q: compare(q, n, PREDICTED[n]))
            else:
                p.report(part, lambda n=name, q=q: both(q, n))
    p.finish()
