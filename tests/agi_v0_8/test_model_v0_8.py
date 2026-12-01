"""The rule v0.8 adds (models/agi_v0_8), apart from the registered claims."""

from models.agi_v0_7 import v0_7
from models.agi_v0_8 import effort, v0_8
from tests.agi_v0_8 import today
from tests.agi_v0_8.common import DEFAULT, fixed


def test_fade_off_is_v0_7():
    old = v0_7.build(start={"a_objective": "aligned"}).compile(profile=v0_7.OBJECTIVE_PROFILES)
    new = v0_8.build(start={"a_objective": "aligned"}, fade=False)
    new = new.compile(profile=v0_8.OBJECTIVE_PROFILES)
    (a,), (b,) = old.initial_states(), new.initial_states()
    assert a == b and old.available(a) == new.available(b)
    assert [v.name for v in new.variables] == [v.name for v in old.variables]


def test_suspicion_fades_from_suspected_only():
    cm = fixed("aligned", DEFAULT)
    (s0,) = cm.initial_states()
    i = cm.actor_names.index("Nature")
    fades = cm.actors[i].action_index("suspicion_fades")
    assert fades not in cm.available(s0)[i]
    now = today.state(cm)
    assert fades in cm.available(now)[i]
    move = [c[0] for c in cm.available(now)]
    move[i] = fades
    assert str(cm.state_dict(cm.step(now, move))["a_known"]) == "unknown"
    assert fades not in cm.available(today.state(cm, a_known="known"))[i]


def test_the_fade_has_its_likelihood_and_paths_run_to_the_end():
    cm = fixed("aligned", DEFAULT)
    rule = effort.Rule(cm, "aligned", "optimistic", 3.0)
    now = today.state(cm)
    i = cm.actor_names.index("Nature")
    events = [cm.actors[i].actions[j].name for j in cm.available(now)[i]]
    weights = rule.chance(events, now)
    assert weights[events.index("suspicion_fades")] == 0.15 and abs(sum(weights) - 1) < 1e-9
    for profile in ("optimistic", "pessimistic"):
        got = effort.endings(profile, samples=150, seed=3)
        assert abs(sum(row[-1] for row in got.values()) - 1) < 1e-9
