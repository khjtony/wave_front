"""The rules v0.7 adds (models/agi_v0_7), apart from the registered claims."""

from models.agi_v0_6 import v0_6
from models.agi_v0_7 import effort, v0_7
from tests.agi_v0_7.common import DEFAULT, fixed


def at(cm, **levels):
    (state,) = cm.initial_states()
    state = list(state)
    for name, level in levels.items():
        v = cm.variables[cm.index[name]]
        state[cm.index[name]] = [str(x) for x in v.levels].index(level)
    return tuple(state)


def play(cm, state, **played):
    move = [c[0] for c in cm.available(state)]
    for actor, name in played.items():
        i = cm.actor_names.index(actor)
        j = cm.actors[i].action_index(name)
        assert j in cm.available(state)[i], (actor, name)
        move[i] = j
    return cm.step(state, move)


def level(cm, state, name):
    return str(cm.state_dict(state)[name])


def test_gradual_off_is_v0_6():
    old = v0_6.build(start={"a_objective": "aligned"}).compile(profile=v0_6.OBJECTIVE_PROFILES)
    new = v0_7.build(start={"a_objective": "aligned"}, gradual=False)
    new = new.compile(profile=v0_7.OBJECTIVE_PROFILES)
    assert [v.name for v in new.variables] == [v.name for v in old.variables]
    (a,), (b,) = old.initial_states(), new.initial_states()
    assert a == b and old.available(a) == new.available(b)


def test_a_deployment_raises_autonomy_only_once_society_relies_on_ai():
    cm = fixed("aligned", DEFAULT)
    (s0,) = cm.initial_states()
    assert level(cm, play(cm, s0, L="deploy_agents"), "a_autonomy") == "supervised"
    reliant = at(cm, dependence="med", cap="agi")
    assert level(cm, play(cm, reliant, L="deploy_agents"), "a_autonomy") == "unsupervised"
    assert level(cm, play(cm, s0, H="grant_autonomy"), "a_autonomy") == "unsupervised"


def test_the_sixth_race_lowers_oversight():
    cm = fixed("aligned", DEFAULT)
    (state,) = cm.initial_states()
    for _ in range(5):
        state = play(cm, state, L="race")
        assert level(cm, state, "oversight") == "weak"
    state = play(cm, state, L="race")
    assert level(cm, state, "oversight") == "none" and level(cm, state, "race_run") == "0"


def test_building_from_c2_is_slow_and_one_build_runs_at_a_time():
    cm = fixed("aligned", DEFAULT)
    (s0,) = cm.initial_states()
    i = cm.actor_names.index("L")
    offered = {cm.actors[i].actions[j].name for j in cm.available(s0)[i]}
    assert "scale_slow" in offered and "scale" not in offered
    state = play(cm, s0, L="scale_slow")
    assert level(cm, state, "pending_L_scale_slow") == "9" and level(cm, state, "compute") == "c2"
    built = at(cm, compute="c3")
    offered = {cm.actors[i].actions[j].name for j in cm.available(built)[i]}
    assert "scale" in offered and "scale_slow" not in offered


def test_sampled_paths_run_to_the_end_under_every_goal():
    for profile in ("optimistic", "pessimistic"):
        got = effort.endings(profile, samples=150, seed=3)
        assert abs(sum(row[-1] for row in got.values()) - 1) < 1e-9
