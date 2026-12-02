"""What the study's estimates imply for v0.8 (plan.md section 4, step 6). EXPLORATORY.

Every figure here is exploratory, given the model, its effort scores and the owner's priors:
a sampled share is a likelihood given the model, not a forecast. No model file is edited:
the two chance likelihoods are replaced in a subclass of v0.8's rule.

- Replay: the share of 10,000 sampled paths from S0 (January 2025) on which government
  suspicion (``a_known``) has moved from its start level at step 11 (November 2026), as in
  claim U3 (tests/agi_v0_8/scenarios/test_U3.py).
- From today: the likelihood of losing control by the end of 2032 on 10,000 paths sampled
  from today's state, as in claim U4 (tests/agi_v0_8/today.py, tests/agi_v0_8/common.py).

Run from the repository root (about half an hour for the full grid):

    PYTHONPATH=. .venv/bin/python research/evidence/studies/suspicion/implied.py [--check]
"""

from __future__ import annotations

import json
import sys
import time
from pathlib import Path

from models.agi_v0_6 import effort as base
from models.agi_v0_8 import effort as v08
from tests.agi_v0_8.common import LOSS, SAMPLES, SEED, TODAY
from tests.agi_v0_8.today import AT, state

HERE = Path(__file__).resolve().parent
PROFILES = ("optimistic", "pessimistic")
FACTOR = 3.0
REGISTERED = {"fade": v08.FADE, "onset": base.CHANCE["agent_incident"]}


def rule(fade: float, onset: float) -> type:
    """v0.8's rule with the fade and onset likelihoods replaced (nothing else changes)."""

    class StudyRule(v08.Rule):
        chance_table = base.CHANCE | {"agent_incident": onset, "suspicion_fades": fade}

    return StudyRule


def replay_share(profile: str, fade: float, onset: float) -> float:
    shares = base.replay(
        profile, SAMPLES, SEED, TODAY, FACTOR, compiled=v08.compiled, rule=rule(fade, onset)
    )
    return shares["a_known"]


def loss_from_today(profile: str, fade: float, onset: float) -> float:
    """tests/agi_v0_8/today.py's ``endings`` with no switch or shift, and this rule."""

    def start(cm):
        return state(cm)

    ends = v08.endings(profile, SAMPLES, SEED, FACTOR, AT, rule=rule(fade, onset), start=start)
    return sum(ends.get(name, [0.0] * len(AT))[-1] for name in LOSS)


def run(fade: float, onset: float) -> dict:
    out = {"fade": fade, "onset": onset}
    for p in PROFILES:
        out[p] = {
            "suspected_at_step_11": round(replay_share(p, fade, onset), 4),
            "loss_of_control_by_2032_from_today": round(loss_from_today(p, fade, onset), 4),
        }
    return out


def main() -> None:
    if "--check" in sys.argv:
        t = time.time()
        print("registered values:", run(**REGISTERED), f"{time.time() - t:.0f} s")
        return
    est = json.loads((HERE / "estimate.json").read_text(encoding="utf-8"))
    fade_rows = est["fade"]["by_window"]
    onset_rows = est["onset"]["by_window"]
    implied = {
        "status": "EXPLORATORY: given the model, its effort scores and the owner's priors. Not "
        "a finding of the model and not a forecast",
        "what": "suspected_at_step_11: share of 10,000 paths from S0 with government suspicion "
        "moved from 'unknown' at step 11 (November 2026); the reading of November 2026 says "
        "'suspected'. loss_of_control_by_2032_from_today: likelihood of the five endings in "
        "which people lose control by the end of 2032, from today's state. Factor 3, seed "
        "20261130, both prior profiles",
        "inputs": "fade from 'A with B (A core, strict)'; onset from body A core, strict "
        "reading, wide agent deployment from 23 January 2025; point, low and high of each",
        "registered": run(**REGISTERED),
        "by_window": {},
    }
    for w in ("6 months", "12 months", "18 months"):
        f = fade_rows[w]["A with B (A core, strict)"]
        o = onset_rows[w]["strict"]["primary"]
        fades = {"low": f["low"], "point": f["point"], "high": f["high"]}
        onsets = {"low": o["low"], "point": o["point"], "high": o["high"]}
        grid = {
            f"fade {fk}, onset {ok}": run(fv, ov)
            for fk, fv in fades.items()
            for ok, ov in onsets.items()
        }
        row = {
            "fade": fades,
            "onset": onsets,
            "grid": grid,
            "fade only (onset kept at 10%)": run(fades["point"], REGISTERED["onset"]),
            "onset only (fade kept at 15%)": run(REGISTERED["fade"], onsets["point"]),
        }
        for p in PROFILES:
            for k in ("suspected_at_step_11", "loss_of_control_by_2032_from_today"):
                vals = [g[p][k] for g in grid.values()]
                row.setdefault("range", {}).setdefault(p, {})[k] = [min(vals), max(vals)]
        implied["by_window"][w] = row
        print(w, row["grid"]["fade point, onset point"], row["range"], flush=True)
    est["implied"] = implied
    (HERE / "estimate.json").write_text(
        json.dumps(est, ensure_ascii=False, indent=1) + "\n", encoding="utf-8"
    )


if __name__ == "__main__":
    main()
