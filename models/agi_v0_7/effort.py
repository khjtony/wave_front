"""The effort rule on v0.7's model: v0.6's scores, likelihoods and sampler unchanged
(``models/agi_v0_6/effort.py``), with the slow build of computing power scored as the
ordinary one."""

from __future__ import annotations

from functools import lru_cache

from models.agi_v0_6 import effort as base
from models.agi_v0_7 import v0_7
from wavefront.model.compile import CompiledModel

FACTOR, STATE = base.FACTOR, base.STATE


class Rule(base.Rule):
    l_scores = base.L_SCORES | {"scale_slow": base.L_SCORES["scale"]}


@lru_cache(maxsize=None)
def compiled(objective: str) -> CompiledModel:
    return v0_7.build(start={"a_objective": objective}).compile(profile=v0_7.OBJECTIVE_PROFILES)


def replay(profile: str, samples: int, seed: int, steps: int, factor: float = FACTOR) -> dict:
    return base.replay(profile, samples, seed, steps, factor, compiled=compiled, rule=Rule)


def endings(profile, samples, seed, factor=FACTOR, at=(24, 36, 48), rule=Rule, start=None):
    """As v0.6's; ``start(cm)`` gives another start state and ``at`` then counts from it."""
    return base.endings(
        profile, samples, seed, factor, at, compiled=compiled, rule=rule, start=start
    )
