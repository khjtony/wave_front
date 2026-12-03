"""How much each change of today's state moves the likelihood that peaceful coexistence is
broken (the owner, 3 December 2026). Exploratory: a read-out without predictions, on v0.9.

One change at a time from today's state (tests/agi_v0_9/today.py), 100,000 sampled paths to
the end of 2032 for each, factor 3, both prior profiles:

- every other level of each of the nineteen state variables;
- each switch the state carries beside them (a pause in force, the companies nationalised,
  a threat to the frontier AI on record);
- each option of the model turned off.

A changed level is only where the path starts: the rules move it again. Writes
reports/agi_v0_9_sensitivity.json.

    PYTHONPATH=. python scripts/agi_v0_9_sensitivity.py
"""

from __future__ import annotations

import json
import multiprocessing
from pathlib import Path

from models.agi_v0_9 import effort
from tests.agi_v0_9.common import SEED
from tests.agi_v0_9.today import AT, state

SAMPLES = 100_000
OUT = Path(__file__).resolve().parents[1] / "reports" / "agi_v0_9_sensitivity.json"
FLAGS = ("paused", "nationalized", "threat")
# ``expansion`` is left out: without it the expansionist goal of the priors does not exist.
OPTIONS = ("pressure", "hosting", "open_adoption", "reclaim")


def cases() -> dict[str, dict]:
    cm = effort.compiled("aligned")
    now = cm.state_dict(state(cm))
    out: dict[str, dict] = {"today": {}}
    for name in (*effort.STATE, *FLAGS):
        for level in cm.variables[cm.index[name]].levels:
            if str(level) != str(now[name]):
                out[f"{name} = {level}"] = {"switch": (name, str(level)), "from": str(now[name])}
    for name in OPTIONS:
        out[f"option {name} off"] = {"knobs": ((name, False),)}
    return out


def run(job: tuple[str, str, dict]) -> tuple[str, str, dict]:
    profile, label, case = job

    def start(cm):
        s = list(state(cm))
        if "switch" in case:
            name, level = case["switch"]
            i = cm.index[name]
            s[i] = [str(x) for x in cm.variables[i].levels].index(level)
        return tuple(s)

    got = effort.coexistence(
        profile, SAMPLES, SEED, 3.0, AT, True, start=start, knobs=case.get("knobs", ())
    )
    return profile, label, got | {"from": case.get("from")}


def main() -> None:
    todo = cases()
    jobs = [(q, label, case) for q in ("optimistic", "pessimistic") for label, case in todo.items()]
    out: dict = {"samples": SAMPLES, "seed": SEED, "by": ["2028", "2030", "2032"]}
    with multiprocessing.get_context("fork").Pool(18) as pool:
        for profile, label, got in pool.imap_unordered(run, jobs):
            out.setdefault(profile, {})[label] = got
    for q in ("optimistic", "pessimistic"):
        out[q] = {label: out[q][label] for label in todo}
    OUT.write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
