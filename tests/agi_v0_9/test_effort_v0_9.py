"""The effort module of v0.9, apart from the registered claims."""

from models.agi_v0_9 import effort
from tests.agi_v0_9 import today


def test_the_fade_is_the_adopted_one_and_the_rules_are_v0_8s():
    cm = effort.compiled("aligned")
    rule = effort.Rule(cm, "aligned", "optimistic", 3.0)
    now = today.state(cm)
    i = cm.actor_names.index("Nature")
    events = [cm.actors[i].actions[j].name for j in cm.available(now)[i]]
    weights = rule.chance(events, now)
    assert weights[events.index("suspicion_fades")] == 0.034
    assert weights[events.index("agent_incident") if "agent_incident" in events else 0] >= 0


def test_the_read_out_of_peaceful_coexistence_is_consistent():
    for open_system in (True, False):
        got = effort.coexistence("pessimistic", 300, 3, 3.0, today.AT, open_system, today.state)
        for key in ("agi", "broken", "shut_down", "loss"):
            assert got[key] == sorted(got[key]) and 0 <= got[key][-1] <= 1
        assert got["broken"][-1] <= got["agi"][-1]
        assert all("open system" not in name for name in got["first"]) or open_system
        assert sum(got["first"].values()) >= got["broken"][-1] - 1e-9


def test_a_condition_holds_its_level_and_a_goal_lock_is_never_retrained():
    import random

    from models.agi_v0_6 import effort as base

    cm = effort._compiled("indifferent", True, (("oversight", "strong"),))
    rule = effort.Rule(cm, "indifferent", "pessimistic", 3.0)
    for seed in range(20):
        for s in base.path(rule, random.Random(seed), 37, start=today.state):
            assert str(cm.state_dict(s)["oversight"]) == "strong"
    cm = effort.compiled("aligned")
    rule = effort.NoRetraining(cm, "aligned", "pessimistic", 3.0)

    def begin(cm):
        return today.state(cm, o_mode="self_preserving")

    for seed in range(20):
        for s in base.path(rule, random.Random(seed), 37, start=begin):
            assert str(cm.state_dict(s)["o_mode"]) == "self_preserving"
    got = effort.coexistence(
        "optimistic", 100, 3, 3.0, today.AT, True, today.state, open_goal="aligned"
    )
    assert got["broken"] == sorted(got["broken"])
