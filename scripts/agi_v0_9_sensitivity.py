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

With the argument ``s0`` the same read-out starts from S0 (January 2025, step 0) and writes
reports/agi_v0_9_sensitivity_s0.json; its columns are the end of 2028, 2030, a window as long
as today's (37 steps, to March 2031) and the end of 2032.
"""

from __future__ import annotations

import json
import multiprocessing
import sys
from pathlib import Path

from models.agi_v0_9 import effort
from tests.agi_v0_9.common import SEED
from tests.agi_v0_9.today import AT, state

SAMPLES = 100_000
OUT = Path(__file__).resolve().parents[1] / "reports" / "agi_v0_9_sensitivity.json"
FROM_S0 = sys.argv[1:] == ["s0"]
if FROM_S0:
    OUT = OUT.with_name("agi_v0_9_sensitivity_s0.json")
    AT = (24, 36, 37, 48)
FLAGS = ("paused", "nationalized", "threat")
# ``expansion`` is left out: without it the expansionist goal of the priors does not exist.
OPTIONS = ("pressure", "hosting", "open_adoption", "reclaim")


def begin(cm):
    return cm.initial_states()[0] if FROM_S0 else state(cm)


def cases() -> dict[str, dict]:
    cm = effort.compiled("aligned")
    now = cm.state_dict(begin(cm))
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
        s = list(begin(cm))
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
    by = ["2028", "2030", "37 steps", "2032"] if FROM_S0 else ["2028", "2030", "2032"]
    out: dict = {"samples": SAMPLES, "seed": SEED, "by": by, "from": "S0" if FROM_S0 else "today"}
    with multiprocessing.get_context("fork").Pool(18) as pool:
        for profile, label, got in pool.imap_unordered(run, jobs):
            out.setdefault(profile, {})[label] = got
    for q in ("optimistic", "pessimistic"):
        out[q] = {label: out[q][label] for label in todo}
    OUT.write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
