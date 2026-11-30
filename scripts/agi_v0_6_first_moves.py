"""Exploratory, after the registered run of Z3 (docs/agi_v0_6.html section 9): on sampled
paths of 11 steps under the effort rule, which actions are played how often, and what was
played in the step each watched level first moved.

    PYTHONPATH=. python scripts/agi_v0_6_first_moves.py

Not a claim and not a finding: it explains why Z3 did not hold.
"""

from __future__ import annotations

import collections
import random

from models.agi_v0_6 import effort

SAMPLES, SEED, STEPS, PROFILE = 3000, 5, 11, "optimistic"
WATCH = ("a_autonomy", "oversight", "compute", "energy_slack", "opinion", "dependence")


def main() -> None:
    p = effort.priors()
    goals, weights = p["goals"], p["profiles"][PROFILE]["frontier"]
    rng = random.Random(SEED)
    rules = {g: effort.Rule(effort.compiled(g), g, PROFILE, effort.FACTOR) for g in goals}
    first: dict = collections.defaultdict(collections.Counter)
    when: dict = collections.defaultdict(list)
    plays: dict = collections.defaultdict(collections.Counter)
    steps = 0
    for _ in range(SAMPLES):
        rule = rules[rng.choices(goals, weights)[0]]
        cm = rule.cm
        states, moves = effort.path(rule, rng, STEPS, with_moves=True)
        seen: set[str] = set()
        for t, (a, b, played) in enumerate(zip(states, states[1:], moves, strict=False)):
            steps += 1
            for actor in ("H", "L"):
                plays[actor][played[actor]] += 1
            before, after = cm.state_dict(a), cm.state_dict(b)
            for name in WATCH:
                if name in seen or str(before[name]) == str(after[name]):
                    continue
                seen.add(name)
                when[name].append(t + 1)
                step = f"{before[name]} to {after[name]}"
                first[name][(step, played["H"], played["L"], played["Nature"])] += 1
    for name in WATCH:
        order = sorted(when[name])
        share, median = len(order) / SAMPLES, order[len(order) // 2]
        print(f"{name}: moved on {share:.1%}, median first step {median}")
        for key, n in first[name].most_common(3):
            print(f"    {n / SAMPLES:.1%}  {key}")
    for actor in ("H", "L"):
        print(actor, {k: round(n / steps, 3) for k, n in plays[actor].most_common()})


if __name__ == "__main__":
    main()
