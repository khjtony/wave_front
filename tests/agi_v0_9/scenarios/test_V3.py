"""V3, registered 2026-12-03 in docs/agi_v0_9.html section 3, before v0.9's effort module."""

from tests.agi_v0_9.common import Parts, first_sight, need
from tests.agi_v0_9.today import coexistence

CLAIM = {
    "id": "V3",
    "from_state": "today's state, with the open-weight AI system and without it "
    "(`open_system=False`), the fade at 3.4%, factor 3, 10,000 sampled paths to the end of "
    "2032 under each prior profile",
    "claim": (
        "the owner's comparison of 3 December 2026: Srt against Srt without the open-weight "
        "model. Read out for each: the likelihood that peaceful coexistence is broken by the "
        "end of 2028, 2030 and 2032, what broke it first, the likelihood that AGI has "
        "arrived, and the likelihood of losing control. Peaceful coexistence is the "
        "glossary's (`balance_coexist`): AGI exists, the human-AI relation is not hostile, "
        "human power is at least normal, society is not living on AI, no AI system is in "
        "total control (nor the open system beyond partial control) and no footprint passes "
        "a third of resources. It is broken on a path at the first step, from the arrival of "
        "AGI on, at which one of those fails. Predicted, the direction only: with the "
        "open-weight system both the break of peaceful coexistence and the loss of control "
        "by the end of 2032 are likelier than without it, under both profiles. A likelihood "
        "given the model, the scores and the owner's priors; without the open system the "
        "open-weight prior plays no part"
    ),
    "expected": "likelier with the open-weight system: the break, and the loss of control",
}
PROFILES = ("optimistic", "pessimistic")


def likelier(profile: str, what: str):
    with_o, without = coexistence(profile, True)[what][-1], coexistence(profile, False)[what][-1]
    need(with_o > without, f"with the open system {with_o:.1%}, without it {without:.1%}")
    return {"with the open-weight system": with_o, "without it": without}


@first_sight
def test_V3():
    p = Parts("V3")
    for q in PROFILES:
        p.check(
            f"peaceful coexistence broken by 2032 is likelier with the open system, {q}",
            lambda q=q: likelier(q, "broken"),
        )
        p.check(
            f"loss of control by 2032 is likelier with the open system, {q}",
            lambda q=q: likelier(q, "loss"),
        )
        for open_system in (True, False):
            word = "with" if open_system else "without"
            p.report(
                f"the read-out {word} the open-weight system, {q}",
                lambda q=q, o=open_system: coexistence(q, o),
            )
    p.finish()
