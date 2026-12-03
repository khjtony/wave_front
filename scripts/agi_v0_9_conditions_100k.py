"""V4's read-out again with 100,000 sampled paths for each condition (the owner, 3 December
2026), beside the registered 10,000. Same seed, so the first 10,000 paths are the registered
ones. Writes reports/agi_v0_9_conditions_100k.json.

    PYTHONPATH=. python scripts/agi_v0_9_conditions_100k.py
"""

from __future__ import annotations

import json
import multiprocessing
from pathlib import Path

from models.agi_v0_9 import effort
from tests.agi_v0_9.common import SEED
from tests.agi_v0_9.scenarios.test_V4 import CONDITIONS
from tests.agi_v0_9.today import AT, state

SAMPLES = 100_000
OUT = Path(__file__).resolve().parents[1] / "reports" / "agi_v0_9_conditions_100k.json"
CASES = {"no condition": ((), None), **{k: v[:2] for k, v in CONDITIONS.items()}}


def run(job: tuple[str, str]) -> tuple[str, str, dict]:
    profile, name = job
    hold, goal = CASES[name]
    got = effort.coexistence(
        profile, SAMPLES, SEED, 3.0, AT, True, start=state, hold=hold, open_goal=goal
    )
    return profile, name, got


def main() -> None:
    jobs = [(q, name) for q in ("optimistic", "pessimistic") for name in CASES]
    out: dict = {"samples": SAMPLES, "seed": SEED, "by": ["2028", "2030", "2032"]}
    with multiprocessing.get_context("fork").Pool(16) as pool:
        for profile, name, got in pool.imap_unordered(run, jobs):
            out.setdefault(profile, {})[name] = got
    OUT.write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
