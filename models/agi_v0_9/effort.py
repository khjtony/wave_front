"""The effort rule of v0.9 (docs/agi_v0_9.html): v0.8's model and scores, with the chance that
government suspicion fades taken from the evidence study of 1 December 2026
(research/evidence/studies/suspicion/), and the read-out of peaceful coexistence."""

from __future__ import annotations

from functools import lru_cache

from models.agi_v0_6 import effort as base
from models.agi_v0_7 import effort as v0_7
from models.agi_v0_8 import v0_8
from wavefront.model import V
from wavefront.model.compile import CompiledModel

FACTOR, STATE = base.FACTOR, base.STATE
# A step, while suspicion is at suspected: the 12-month quiet window, 18 fades in 528 steps
# at risk (range 2.0% to 5.3%). The owner, 3 December 2026.
FADE = 0.034
LOSS = ("EXTINCTION", "SILENT_TAKEOVER", "OPEN_TAKEOVER", "CROWDED_OUT", "DISEMPOWERMENT")


class Rule(v0_7.Rule):
    chance_table = base.CHANCE | {"suspicion_fades": FADE}


class NoRetraining(Rule):
    """The public never retrains the open system (a goal lock, V4)."""

    def chance(self, names, state):
        out = super().chance(names, state)
        if "none" in names:
            for i, name in enumerate(names):
                if name.startswith("retrain_"):
                    out[names.index("none")] += out[i]
                    out[i] = 0.0
        return out


@lru_cache(maxsize=None)
def _compiled(
    objective: str, open_system: bool, hold: tuple = (), knobs: tuple = ()
) -> CompiledModel:
    options = {"open_system": open_system, **dict(knobs)}
    model = v0_8.build(start={"a_objective": objective}, hold=dict(hold), **options)
    return model.compile(profile=v0_8.OBJECTIVE_PROFILES)


def compiled(objective: str) -> CompiledModel:
    return _compiled(objective, True)


def replay(profile: str, samples: int, seed: int, steps: int, factor: float = FACTOR) -> dict:
    return base.replay(profile, samples, seed, steps, factor, compiled=compiled, rule=Rule)


def endings(profile, samples, seed, factor=FACTOR, at=(24, 36, 48), rule=Rule, start=None):
    return base.endings(
        profile, samples, seed, factor, at, compiled=compiled, rule=rule, start=start
    )


def _parts(cm: CompiledModel, open_system: bool) -> dict:
    """The parts of peaceful coexistence other than "AGI exists", each as a test of a state
    that is true when the part has failed (models/agi_v0_8: ``balance_coexist``)."""
    large = ["large", "dominant"]
    parts = {
        "the human-AI relation turned hostile": V.trust == "hostile",
        "human power fell below normal": V.h_power < "normal",
        "society came to live on AI": V.dependence == "lock_in",
        "the frontier AI took total control": V.a_control == "total",
        "the frontier AI's footprint passed a third": V.a_footprint.is_in(large),
    }
    if open_system:
        parts["the open system took more than partial control"] = V.o_control > "partial"
        parts["the open system's footprint passed a third"] = V.o_footprint.is_in(large)
    return {name: cm.compile_expr(expr) for name, expr in parts.items()}


def coexistence(
    profile,
    samples,
    seed,
    factor,
    at,
    open_system: bool,
    start=None,
    hold=(),
    open_goal=None,
    knobs=(),
) -> dict:
    """On ``samples`` paths from ``start``, by each step of ``at``: the share on which AGI
    has arrived (``agi``); on which peaceful coexistence has been broken (``broken``: from the
    arrival of AGI on, the first step at which another part of it fails); on which the AGI
    was shut down before any such break (``shut_down``: capability back below AGI, which ends
    the coexistence without breaking it); and on which people have lost control (``loss``).
    ``first`` is what failed at the break, as shares of all paths by the last step of ``at``
    (several can fail in one step). ``hold``: (variable, level) pairs the model holds fixed.
    ``open_goal``: the open system's goal, set in the start state and never retrained.
    ``knobs``: (option, value) pairs of the model's build."""

    def build(objective: str) -> CompiledModel:
        return _compiled(objective, open_system, tuple(hold), tuple(knobs))

    begin, rule_class = start, Rule
    if open_goal is not None:
        rule_class = NoRetraining

        def begin(cm):
            state = list(cm.initial_states()[0] if start is None else start(cm))
            i = cm.index["o_mode"]
            state[i] = [str(x) for x in cm.variables[i].levels].index(open_goal)
            return tuple(state)

    counts = {name: [0] * len(at) for name in ("agi", "broken", "shut_down", "loss")}
    first: dict[str, int] = {}
    tests: dict[int, tuple] = {}
    paths = base.sample(
        profile, samples, seed, max(at), factor, compiled=build, rule=rule_class, start=begin
    )
    for rule, states in paths:
        cm = rule.cm
        if id(cm) not in tests:
            tests[id(cm)] = (cm.compile_expr(V.cap >= "agi"), _parts(cm, open_system))
        is_agi, parts = tests[id(cm)]
        arrived = broke = shut = None
        for i, state in enumerate(states):
            if arrived is None:
                if not is_agi(state):
                    continue
                arrived = i
            failed = [name for name, test in parts.items() if test(state)]
            if failed:
                broke = i
                for name in failed:
                    first[name] = first.get(name, 0) + 1
                break
            if shut is None and not is_agi(state):
                shut = i
        ended = len(states) - 1
        lost = cm.is_terminal(states[-1]) and cm.ending_of(states[-1]) in LOSS
        for k, step in enumerate(at):
            counts["agi"][k] += arrived is not None and arrived <= step
            counts["broken"][k] += broke is not None and broke <= step
            counts["shut_down"][k] += shut is not None and shut <= step
            counts["loss"][k] += lost and ended <= step
    out: dict = {name: [n / samples for n in row] for name, row in counts.items()}
    out["first"] = {k: n / samples for k, n in sorted(first.items(), key=lambda kv: -kv[1])}
    return out
