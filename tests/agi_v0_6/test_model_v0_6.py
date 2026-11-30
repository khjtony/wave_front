"""The rules v0.6 adds (models/agi_v0_6) and its effort rule, apart from the registered claims."""

import random

from models.agi_v0_5 import v0_5
from models.agi_v0_6 import effort
from tests.agi_v0_6.common import DEFAULT, S0, V05, fixed


def names(cm):
    return [(a.name, [x.name for x in a.actions]) for a in cm.actors]


def test_the_knobs_off_give_v0_5s_variables_and_actions():
    old = v0_5.build(start={"a_objective": "aligned"}).compile(profile=v0_5.OBJECTIVE_PROFILES)
    new = fixed("aligned", V05)
    assert [v.name for v in new.variables] == [v.name for v in old.variables]
    assert names(new) == names(old)
    (a,), (b,) = old.initial_states(), new.initial_states()
    assert a == b and old.available(a) == new.available(b)


def test_the_study_is_48_steps_and_the_start_is_s0():
    cm = fixed("aligned", DEFAULT)
    (state,) = cm.initial_states()
    levels = cm.state_dict(state)
    assert all(str(levels[k]) == str(v) for k, v in S0.items())
    assert len(cm.variables[cm.index["tick"]].levels) == 49
    assert set(effort.STATE) == set(S0)


def at(cm, **levels):
    (state,) = cm.initial_states()
    state = list(state)
    for name, level in levels.items():
        v = cm.variables[cm.index[name]]
        state[cm.index[name]] = [str(x) for x in v.levels].index(level)
    return tuple(state)


def offered(cm, state, actor):
    i = cm.actor_names.index(actor)
    return {cm.actors[i].actions[j].name for j in cm.available(state)[i]}


def test_a_breakthrough_is_available_at_c2_and_an_incident_from_medium_reliance():
    cm = fixed("aligned", DEFAULT)
    (s0,) = cm.initial_states()
    assert "breakthrough" in offered(cm, s0, "Nature")
    assert "agent_incident" not in offered(cm, s0, "Nature")
    reliant = at(cm, dependence="med")
    assert "agent_incident" in offered(cm, reliant, "Nature")
    i = cm.actor_names.index("Nature")
    move = [c[0] for c in cm.available(reliant)]
    move[i] = cm.actors[i].action_index("agent_incident")
    after = cm.state_dict(cm.step(reliant, move))
    assert str(after["trust"]) == "wary" and str(after["a_known"]) == "suspected"
    assert "breakthrough" not in offered(fixed("aligned", V05), s0, "Nature")
    assert "agent_incident" not in offered(cm, at(cm, dependence="med", cap="agi"), "Nature")


def test_self_improvement_is_slow_below_c4_and_one_runs_at_a_time():
    cm = fixed("indifferent", DEFAULT)
    assert "self_improve_slow" in offered(cm, at(cm, cap="agi", compute="c2"), "A")
    assert "self_improve" not in offered(cm, at(cm, cap="agi", compute="c2"), "A")
    assert "self_improve" in offered(cm, at(cm, cap="si1", compute="c4"), "A")
    busy = at(cm, cap="agi", compute="c4", pending_A_self_improve_slow="2")
    assert "self_improve" not in offered(cm, busy, "A")
    slow = cm.variables[cm.index["pending_A_self_improve_slow"]]
    assert len(slow.levels) == 6  # 3 quarters are 5 two-month steps


def test_effort_follows_the_state():
    cm = fixed("aligned", DEFAULT)
    rule = effort.Rule(cm, "aligned", "optimistic", 3.0)
    (s0,) = cm.initial_states()
    assert rule.effort("H", "regulate_up", s0, 0, 0) == 2  # 1, dearer alone in a race
    assert rule.effort("H", "propose_treaty", s0, 0, 0) == 2
    alarmed = at(cm, a_known="suspected", belief_H="near")
    assert rule.effort("H", "regulate_up", alarmed, 0, 0) == 0
    assert rule.effort("H", "regulate_up", alarmed, 0, 2) == 1  # after a lobby
    assert rule.effort("H", "idle", alarmed, 0, 0) == 2
    assert rule.effort("H", "pause_mandate", at(cm, dependence="high"), 0, 0) == 4
    assert rule.effort("A", "expand", s0, 0, 0) == 2 and rule.effort("O", "expand", s0, 0, 0) == 3


def test_chance_sums_to_one_and_a_path_is_reproducible():
    cm = fixed("aligned", DEFAULT)
    rule = effort.Rule(cm, "aligned", "pessimistic", 3.0)
    (s0,) = cm.initial_states()
    i = cm.actor_names.index("Nature")
    events = [cm.actors[i].actions[j].name for j in cm.available(s0)[i]]
    weights = rule.chance(events, s0)
    assert abs(sum(weights) - 1) < 1e-9 and weights[events.index("breakthrough")] == 0.05
    one = effort.path(rule, random.Random(7), 12)
    assert one == effort.path(rule, random.Random(7), 12) and 2 <= len(one) <= 13
