"""Shared machinery for the AGI v0.6 claims (docs/agi_v0_6.html).

v0.6 is v0.5 with the clock started in January 2025 (48 two-month steps to the end of 2032),
AGI and self-improvement available from computing power c2 with longer delays, a chance
event for incidents of agents below AGI, and an effort rule that turns the state into the
likelihood of each action (``models/agi_v0_6/effort.py``). A build is named by its knobs;
``c2_enough=False`` with ``incident=False`` and ``study_quarters=24`` is v0.5 exactly.
Parts are logged to ``reports/agi_v0_6_parts.jsonl`` when ``WF_FIRST_SIGHT_AGI_V06=1``. The
model is imported inside the functions, so that this registration could be committed before
``models/agi_v0_6`` existed.
"""

from __future__ import annotations

import json
import os
from collections.abc import Mapping, Sequence
from functools import lru_cache
from pathlib import Path

import pytest

from tests.agi import common as agi
from wavefront.model.compile import CompiledModel

ROOT = Path(__file__).resolve().parents[2]
PARTS_LOG = ROOT / "reports" / "agi_v0_6_parts.jsonl"
FIRST_SIGHT = os.environ.get("WF_FIRST_SIGHT_AGI_V06") == "1"
first_sight = pytest.mark.skipif(
    not FIRST_SIGHT,
    reason="AGI v0.6 claims run on WF_FIRST_SIGHT_AGI_V06=1 (docs/agi_v0_6.html section 8)",
)
OBJECTIVES = ("aligned", "self_preserving", "truth_seeking", "indifferent", "expansionist")
# The search length: the whole study of v0.6 (48 two-month steps); 36 on v0.5's builds.
K = 48
K_V05 = 36
# November 2026, counted in two-month steps from January 2025.
TODAY = 11
Build = Mapping[str, bool | int]
_V04 = {"open_system": True, "pressure": True, "hosting": True, "open_adoption": True}
_V04 |= {"treaty_delay": 1, "expansion": True, "reclaim": True, "ceiling": False, "counter": False}
# The registered build: January 2025 to the end of 2032, both AI systems, the new rules.
DEFAULT: dict[str, bool | int] = {**_V04, "step_months": 2, "study_quarters": 32}
DEFAULT |= {"c2_enough": True, "incident": True}
# v0.5 again (Z1): its clock and none of the new rules.
V05: dict[str, bool | int] = {**_V04, "step_months": 2, "study_quarters": 24}
V05 |= {"c2_enough": False, "incident": False}
# The start state and the four levels the reading of November 2026 moved (docs/agi_v0_6.html
# section 2; research/states/s0.json and srt.json at registration).
S0 = {"cap": "sub_agi", "compute": "c2", "energy_slack": "med", "regime": "voluntary"}
S0 |= {"coord": "race", "opinion": "mixed", "dependence": "low", "oversight": "weak"}
S0 |= {"a_autonomy": "supervised", "a_control": "none", "a_known": "unknown"}
S0 |= {"a_rights": "none", "h_power": "normal", "trust": "cooperative", "belief_H": "distant"}
S0 |= {"o_cap": "sub_agi", "o_mode": "safeguarded", "o_control": "none"}
S0 |= {"hosting_restricted": False}
MOVED = {"belief_H": "near", "dependence": "med", "trust": "wary", "a_known": "suspected"}
# The endings in which people lose control.
LOSS = ("EXTINCTION", "SILENT_TAKEOVER", "OPEN_TAKEOVER", "CROWDED_OUT", "DISEMPOWERMENT")
SAMPLES, SEED = 10_000, 20261130


def key(build: Build, profiles: Sequence[str] = ()) -> str:
    return json.dumps({"build": dict(build), "profiles": sorted(profiles)}, sort_keys=True)


def compiled(spec: str, objective: str | None = None) -> CompiledModel:
    """The build of ``spec`` with the AI true to its goal and the profiles of the spec."""
    from models.agi_v0_6 import v0_6

    got = json.loads(spec)
    start = {} if objective is None else {"a_objective": objective}
    model = v0_6.build(start=start, **got["build"])
    return model.compile(profile=(*v0_6.OBJECTIVE_PROFILES, *got["profiles"]))


@lru_cache(maxsize=None)
def _fixed(objective: str, spec: str) -> CompiledModel:
    return compiled(spec, objective)


def fixed(objective: str, build: Build, profiles: Sequence[str] = ()) -> CompiledModel:
    return _fixed(objective, key(build, profiles))


class Parts(agi.Parts):
    """The parts of a v0.6 claim, logged apart from the earlier versions'."""

    def _add(self, part: str, outcome: str, detail: object) -> None:
        self.rows.append((part, outcome, str(detail)))
        if FIRST_SIGHT:
            PARTS_LOG.parent.mkdir(exist_ok=True)
            row = {"claim": self.claim, "part": part, "outcome": outcome, "detail": detail}
            with PARTS_LOG.open("a", encoding="utf-8") as fh:
                fh.write(json.dumps(row, ensure_ascii=False, default=str) + "\n")


budgeted = agi._budgeted
need = agi.need
