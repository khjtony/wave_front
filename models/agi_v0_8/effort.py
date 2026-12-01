"""The effort rule on v0.8's model: v0.7's, with the likelihood of the one new chance event."""

from __future__ import annotations

from functools import lru_cache

from models.agi_v0_6 import effort as base
from models.agi_v0_7 import effort as v0_7
from models.agi_v0_8 import v0_8
from wavefront.model.compile import CompiledModel

FACTOR, STATE = base.FACTOR, base.STATE
FADE = 0.15  # a step, while suspicion is at suspected (ours; docs/agi_v0_8.html section 2)


class Rule(v0_7.Rule):
    chance_table = base.CHANCE | {"suspicion_fades": FADE}


@lru_cache(maxsize=None)
def compiled(objective: str) -> CompiledModel:
    return v0_8.build(start={"a_objective": objective}).compile(profile=v0_8.OBJECTIVE_PROFILES)


def replay(profile: str, samples: int, seed: int, steps: int, factor: float = FACTOR) -> dict:
    return base.replay(profile, samples, seed, steps, factor, compiled=compiled, rule=Rule)


def endings(profile, samples, seed, factor=FACTOR, at=(24, 36, 48), rule=Rule, start=None):
    return base.endings(
        profile, samples, seed, factor, at, compiled=compiled, rule=rule, start=start
    )
