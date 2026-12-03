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
