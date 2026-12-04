"""The data of the explainer's cosmos view (reports/how_we_calculate.html): 240 paths sampled
from today's state on v0.9, as a tree. Each node is ``[parent, step, status]``; a path stops
where peaceful coexistence breaks (``broken``) or the AGI is shut down (``shut``), or runs to
the end of 2032. Also ``games``, each path as ``[how it ended, steps]``, and the moves of
every path that breaks, for choosing one to tell.

    PYTHONPATH=. python scripts/agi_v0_9_cosmos.py > /tmp/cosmos.json
"""

from __future__ import annotations

import json
import random
import sys

from models.agi_v0_6 import effort as base
from models.agi_v0_9 import effort
from tests.agi_v0_9.today import state
from wavefront.model import V

PATHS, SEED, STEPS, PROFILE = 240, 11, 37, "pessimistic"


def main() -> None:
    p = base.priors()
    goals, weights = p["goals"], p["profiles"][PROFILE]["frontier"]
    rng = random.Random(SEED)
    rules = {g: effort.Rule(effort.compiled(g), g, PROFILE, 3.0) for g in goals}
    nodes: list[list] = [[-1, 0, "start"]]
    index: dict[tuple, int] = {}
    stories = []
    games = []
    for n in range(PATHS):
        goal = rng.choices(goals, weights)[0]
        rule = rules[goal]
        cm = rule.cm
        is_agi = cm.compile_expr(V.cap >= "agi")
        parts = effort._parts(cm, True)
        states, moves = base.path(rule, rng, STEPS, with_moves=True, start=state)
        at, arrived, trail, end = 0, False, [0], "open"
        for i, s in enumerate(states[1:], 1):
            arrived = arrived or is_agi(s)
            failed = [name for name, test in parts.items() if test(s)] if arrived else []
            status = "broken" if failed else "shut" if arrived and not is_agi(s) else "ok"
            key = (at, goal, s)
            if key not in index:
                index[key] = len(nodes)
                nodes.append([at, i, status])
            at = index[key]
            trail.append(at)
            if status != "ok":
                end = status
                break
        games.append([end, len(trail) - 1])
        if end == "broken":
            levels = [
                {k: str(v) for k, v in cm.state_dict(s).items()} for s in states[: len(trail)]
            ]
            stories.append({"path": n, "goal": goal, "nodes": trail, "why": failed})
            stories[-1] |= {"moves": moves[: len(trail) - 1], "levels": levels}
    json.dump({"nodes": nodes, "stories": stories, "games": games}, sys.stdout)


if __name__ == "__main__":
    main()
