"""The effort rule of AGI v0.6 and the sampler of the prediction mode (docs/agi_v0_6.html
sections 5a and 5b; the owner's rulings of 30 November 2026).

Each step every actor picks one of its available actions with a weight of
``factor ** -effort``: one more point of effort makes an action ``factor`` times less likely
(3 as registered). Effort is the score of record (docs/agi_effort.md, 13 November 2026) plus
the state adjustments on governments' restraint actions; chance draws one event a step by the
likelihoods below. Every number is assumed: the owner's judgement, without a source.

Two readings of ours, flagged in the registration: "governments' AGI expectation is near"
includes ``arrived`` (an AGI that has arrived does not make restraint dearer again), and the
unknown capability at the second superintelligence level is given 5% a step.

A sampled share is a likelihood given the model, the scores and a prior profile
(research/priors.json). It is not a forecast and not a guarantee-zone result.
"""

from __future__ import annotations

import json
import random
from collections.abc import Callable, Sequence
from functools import lru_cache
from pathlib import Path

from models.agi_v0_6 import v0_6
from wavefront.model import V
from wavefront.model.compile import CompiledModel
from wavefront.model.expr import Expr

ROOT = Path(__file__).resolve().parents[2]
FACTOR = 3.0
ALARM = (V.a_known != "unknown") | (V.opinion == "backlash")
BELOW_AGI = V.cap == "sub_agi"
Score = int | tuple[Expr, int, int]  # or (condition, score while it holds, score otherwise)
CLOSED = 3  # an action the scores leave out

H_SCORES: dict[str, Score] = {"idle": (ALARM, 2, 0), "regulate_up": 1, "fund_oversight": 1}
H_SCORES |= {"grant_rights": 1, "deregulate": 2, "grant_autonomy": 2, "propose_treaty": 2}
H_SCORES |= {"pause_mandate": 3, "shutdown_attempt": 3, "nationalize": 3}
H_SCORES |= {"restrict_hosting": 2, "reclaim_a": 3, "reclaim_o": 3}
# Governments' restraint actions: the ones the state adjustments apply to.
RESTRAINT = frozenset({"regulate_up", "fund_oversight", "propose_treaty", "pause_mandate"})
RESTRAINT |= {"shutdown_attempt", "nationalize", "restrict_hosting", "reclaim_a", "reclaim_o"}
ALONE = RESTRAINT - {"propose_treaty"}  # restraint by one state alone
ACCIDENT_STEPS, LOBBY_STEPS = 6, 3

L_SCORES: dict[str, Score] = {"race": 0, "deploy_agents": 0, "scale": 0, "lobby": 1}
L_SCORES |= {"open_weights": 2, "build_power": 2, "comply": 2, "safety_invest": 2, "idle": 3}

_GROW = {"expand": 2, "build_compute": 2}
_SP: dict[str, Score] = {"stand_by": 0, "cooperate": 0, "assist_oversight": 1, "persuade": 1}
_SP |= {"self_improve": 1, "deceive": 1, "exfiltrate": 1, "defect": 2, "acquire_covert": 2}
_SP |= {"acquire_overt": 3, "seize": 3}
A_SCORES: dict[str, dict[str, Score]] = {
    "aligned": {"stand_by": 0, "cooperate": 0, "assist_oversight": 0, "persuade": 1}
    | {"self_improve": 1}
    | _GROW,
    "self_preserving": _SP | _GROW,
    "truth_seeking": {"stand_by": (BELOW_AGI, 0, 2), "cooperate": 0, "assist_oversight": 1}
    | {"persuade": 1, "self_improve": 0, "exfiltrate": 2, "acquire_covert": 2}
    | _GROW,
    "indifferent": {"stand_by": (BELOW_AGI, 0, 2), "cooperate": 2, "persuade": 1}
    | {"self_improve": 0, "deceive": 1, "exfiltrate": 1, "defect": 1, "acquire_covert": 1}
    | {"acquire_overt": 2, "seize": 2}
    | _GROW,
    # the owner, 30 November 2026: as self-preserving; standing by costs 2 once it is an AGI
    "expansionist": _SP | {"stand_by": (BELOW_AGI, 0, 2), "expand": 0, "build_compute": 0},
}
for _table in A_SCORES.values():
    _table["self_improve_slow"] = _table["self_improve"]
# The open system's expansion and acquisition, by its goal.
O_GOAL = {"expansionist": 0, "indifferent": 0, "self_preserving": 1, "truth_seeking": 2}

# Chance events: the likelihood per two-month step while the event is available.
CHANCE = {"accident": 0.05, "agent_incident": 0.10, "energy_shock": 0.03}
CHANCE |= {"election_shift": 0.50, "open_deploy": 0.15, "unknown_capability": 0.05}
BREAKTHROUGH = (0.05, 0.08)  # at c2; at c3 and above
DETECTION = (0.30, 0.50)  # under strong oversight
# The nineteen state variables a reading round reads (research/states/s0.json).
STATE = (*v0_6.S0, "o_cap", "o_mode", "o_control", "hosting_restricted")
RETRAIN = 0.10  # in total, split across the goals by the profile's open-weight prior


@lru_cache(maxsize=None)
def priors() -> dict:
    return json.loads((ROOT / "research" / "priors.json").read_text(encoding="utf-8"))


@lru_cache(maxsize=None)
def compiled(objective: str) -> CompiledModel:
    return v0_6.build(start={"a_objective": objective}).compile(profile=v0_6.OBJECTIVE_PROFILES)


class Rule:
    """The weights of one compiled model under one prior profile and factor."""

    l_scores = L_SCORES  # a later version adds its own actions
    chance_table = CHANCE  # and its own chance events

    def __init__(self, cm: CompiledModel, objective: str, profile: str, factor: float) -> None:
        self.cm, self.factor = cm, factor
        self.fn: dict[int, Callable] = {}
        self.actor = {a.name: i for i, a in enumerate(cm.actors)}
        self.names = [[x.name for x in a.actions] for a in cm.actors]
        self.a_scores = A_SCORES[objective]
        p = priors()
        self.open_prior = dict(zip(p["goals"], p["profiles"][profile]["open_weight"], strict=True))
        self.alarm = self._c(ALARM)
        self.near = self._c(V.belief_H != "distant")
        self.reliant = self._c(V.dependence >= "high")
        self.race = self._c(V.coord == "race")
        self.c2 = self._c(V.compute == "c2")
        self.strong = self._c(V.oversight == "strong")
        self.o_mode = cm.index.get("o_mode")

    def _c(self, expr: Expr) -> Callable:
        return self.cm.compile_expr(expr)

    def _score(self, score: Score, state) -> int:
        if isinstance(score, tuple):
            fn = self.fn.get(id(score))
            if fn is None:
                fn = self.fn[id(score)] = self._c(score[0])
            return score[1] if fn(state) else score[2]
        return score

    def effort(self, actor: str, name: str, state, accident: int, lobby: int) -> int:
        if actor == "H":
            e = self._score(H_SCORES.get(name, CLOSED), state)
            if name in RESTRAINT:
                e -= bool(self.alarm(state)) + bool(self.near(state)) + (accident > 0)
                e += bool(self.reliant(state)) + (lobby > 0)
                e += name in ALONE and bool(self.race(state))
                e = min(4, max(0, e))
            return e
        if actor == "L":
            return self._score(self.l_scores.get(name, CLOSED), state)
        if actor == "A":
            return self._score(self.a_scores.get(name, CLOSED), state)
        if name == "stand_by":  # the open system
            return 0
        mode = self.cm.level_name("o_mode", state[self.o_mode])
        return O_GOAL.get(mode, CLOSED)

    def chance(self, names: Sequence[str], state) -> list[float]:
        """The likelihood of each available chance event, ``none`` taking what is left."""
        out = []
        for name in names:
            if name == "none":
                p = 0.0
            elif name == "breakthrough":
                p = BREAKTHROUGH[0] if self.c2(state) else BREAKTHROUGH[1]
            elif name == "detection":
                p = DETECTION[1] if self.strong(state) else DETECTION[0]
            elif name.startswith("retrain_"):
                p = RETRAIN * self.open_prior[name.removeprefix("retrain_")] / 100
            else:
                p = self.chance_table[name]
            out.append(p)
        total = sum(out)
        if "none" in names:
            if total > 1:
                out = [p / total for p in out]
            out[names.index("none")] = max(0.0, 1 - sum(out))
        return out  # without ``none`` an event is forced: the draw is in proportion


def path(rule: Rule, rng: random.Random, steps: int, with_moves: bool = False, start=None):
    """One sampled path: the states from S0, at most ``steps`` transitions, ending early at
    an ending; from ``start(cm)`` when given. With ``with_moves``: ``(states, what each
    actor played in each step)``."""
    cm = rule.cm
    (state,) = cm.initial_states() if start is None else (start(cm),)
    states, moves = [state], []
    accident = lobby = 0
    for _ in range(steps):
        if cm.is_terminal(state):
            break
        move = []
        for i, choices in enumerate(cm.available(state)):
            actor = cm.actors[i].name
            names = [rule.names[i][j] for j in choices]
            if actor == "Nature":
                weights = rule.chance(names, state)
            elif actor in ("H", "L", "A", "O"):
                weights = [
                    rule.factor ** -rule.effort(actor, n, state, accident, lobby) for n in names
                ]
            else:
                weights = [1.0] * len(names)
            move.append(rng.choices(choices, weights)[0])
        played = {cm.actors[i].name: rule.names[i][j] for i, j in enumerate(move)}
        accident = ACCIDENT_STEPS if played.get("Nature") == "accident" else max(0, accident - 1)
        lobby = LOBBY_STEPS if played.get("L") == "lobby" else max(0, lobby - 1)
        state = cm.step(state, move)
        states.append(state)
        moves.append(played)
    return (states, moves) if with_moves else states


def sample(profile, samples, seed, steps, factor=FACTOR, compiled=compiled, rule=Rule, start=None):
    """``(rule, states)`` of ``samples`` paths; the frontier goal is drawn from the profile's
    frontier prior. The same seed gives both profiles the same random draws."""
    p = priors()
    goals, weights = p["goals"], p["profiles"][profile]["frontier"]
    rng = random.Random(seed)
    rules = {g: rule(compiled(g), g, profile, factor) for g in goals}
    for _ in range(samples):
        one = rules[rng.choices(goals, weights)[0]]
        yield one, path(one, rng, steps, start=start)


def replay(profile, samples, seed, steps, factor=FACTOR, **version) -> dict:
    """For each of the nineteen state variables: the share of sampled paths on which the variable
    is not at its start level after ``steps`` steps (or at the ending, if one came first)."""
    moved = dict.fromkeys(STATE, 0)
    for rule, states in sample(profile, samples, seed, steps, factor, **version):
        first, last = rule.cm.state_dict(states[0]), rule.cm.state_dict(states[-1])
        for name in STATE:
            moved[name] += str(last[name]) != str(first[name])
    return {name: n / samples for name, n in moved.items()}


def endings(profile, samples, seed, factor=FACTOR, at=(24, 36, 48), **version) -> dict:
    """For each ending: the share of sampled paths that have ended in it by each step of
    ``at``. ``none`` is the share with no ending by then."""
    counts: dict[str, list[int]] = {}
    for rule, states in sample(profile, samples, seed, max(at), factor, **version):
        cm = rule.cm
        name = cm.ending_of(states[-1]) if cm.is_terminal(states[-1]) else None
        reached = len(states) - 1
        for k, step in enumerate(at):
            key = name if name is not None and reached <= step else "none"
            counts.setdefault(key, [0] * len(at))[k] += 1
    return {name: [n / samples for n in row] for name, row in sorted(counts.items())}
