"""Today's state on v0.9 (docs/agi_v0_8.html section 3): the reading of November 2026 placed
at step 11 of the registered build.

The nineteen state variables are Srt's (the four moved levels over S0), the clock is at step
11, and the deadline of the breakthrough at c2 has run its 11 steps. Everything else the
model keeps is at rest: no countdown is running (no adoption wave, no build of computing
power, no race count) and no record flag is set. That is an assumption: the readings say
nothing about them.
"""

from __future__ import annotations

from functools import lru_cache

from tests.agi.common import with_levels
from tests.agi_v0_9.common import MOVED, SAMPLES, SEED, TODAY

# From today: the end of 2028, 2030 and 2032 are steps 24, 36 and 48 of the study.
AT = (24 - TODAY, 36 - TODAY, 48 - TODAY)
# The readings of November 2026 that are uncertain, with their runner-up level
# (research/states/srt.json at registration). ``o_mode`` is left out: its runner-up,
# non-safeguarded, is not a level of the model.
UNCERTAIN = {"energy_slack": "low", "regime": "mandatory", "dependence": "low"}
UNCERTAIN |= {"oversight": "none", "a_autonomy": "unsupervised", "cap": "agi"}
UNCERTAIN |= {"trust": "cooperative", "a_control": "partial", "a_known": "unknown"}


def state(cm, **switch: str):
    (s0,) = cm.initial_states()
    levels = {**MOVED, "tick": str(TODAY), "fair_progress_c2": str(TODAY), **switch}
    return with_levels(cm, s0, **levels)


@lru_cache(maxsize=None)
def endings(profile: str, factor: float = 3.0, switch: tuple = (), shift: tuple = ()) -> dict:
    """The likelihood of each ending by the end of 2028, 2030 and 2032 on 10,000 paths
    sampled from today. ``switch``: (variable, level) pairs changed in today's state.
    ``shift``: (government action, points) pairs added to that action's effort."""
    from models.agi_v0_9 import effort

    moved = dict(shift)

    class Rule(effort.Rule):
        def effort(self, actor, name, state, accident, lobby):
            e = super().effort(actor, name, state, accident, lobby)
            return max(0, e + moved.get(name, 0)) if actor == "H" else e

    def start(cm):
        return state(cm, **dict(switch))

    return effort.endings(profile, SAMPLES, SEED, factor, AT, rule=Rule, start=start)


@lru_cache(maxsize=None)
def coexistence(profile: str, open_system: bool, factor: float = 3.0) -> dict:
    """From today on 10,000 sampled paths, with or without the open-weight AI system: by the
    end of 2028, 2030 and 2032 the share on which AGI has arrived, on which peaceful
    coexistence has been broken, and on which people have lost control; and what broke it."""
    from models.agi_v0_9 import effort

    return effort.coexistence(profile, SAMPLES, SEED, factor, AT, open_system, start=state)
