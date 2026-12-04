"""The data of the explainer's second figure (reports/how_we_calculate.html): of 100,000 games
sampled from today's state on v0.9 (pessimistic profile), for each of the three commonest ways
peaceful coexistence breaks the 20 games that reach it in the fewest turns, as a tree of their
visible states. Two games share a node
while the nineteen dials read the same turn after turn; a node is ``[parent, turn, kind]``
with kind 1 an ordinary state, 2 the turn AGI arrives, 3 and up the break by its cause. Each
game carries its hops in plain words.

    PYTHONPATH=. python scripts/agi_v0_9_shortest_sampled.py > shortest.json
"""

from __future__ import annotations

import json
import random
import sys

from models.agi_v0_6 import effort as base
from models.agi_v0_9 import effort
from tests.agi_v0_9.today import state
from wavefront.model import V

GAMES, KEEP, SEED, STEPS, PROFILE = 100_000, 20, 11, 37, "pessimistic"
QUIET = {"idle", "stand_by", "none", "record", "record_crowd", "record_land", "record_land_crowd"}
WHO = {"H": "Governments", "L": "AI companies", "A": "The companies' AI", "O": "Free AI"}
WHO |= {"Nature": "Chance"}
SAY = {
    "H.regulate_up": "tighten the rules",
    "H.deregulate": "loosen the rules",
    "H.restrict_hosting": "limit which AI the public may use",
    "H.fund_oversight": "fund inspectors",
    "H.pause_mandate": "order a pause",
    "H.nationalize": "take over the AI companies",
    "H.propose_treaty": "propose a treaty",
    "H.reclaim_a": "take back resources from the AI",
    "H.reclaim_o": "take back resources from free AI",
    "H.shutdown_attempt": "try to switch the AI off",
    "H.grant_autonomy": "let AI work with less supervision",
    "H.grant_rights": "give AI legal protection",
    "L.scale": "build more AI chips",
    "L.scale_slow": "build more AI chips",
    "L.build_power": "build power plants",
    "L.deploy_agents": "roll AI out across society",
    "L.safety_invest": "invest in safety",
    "L.lobby": "lobby the public",
    "L.comply": "pull AI back under supervision",
    "L.race": "race ahead",
    "L.open_weights": "release AI free to download",
    "A.cooperate": "cooperates",
    "A.assist_oversight": "helps the inspectors",
    "A.self_improve": "improves itself",
    "A.self_improve_slow": "improves itself",
    "A.acquire_overt": "openly takes control of systems",
    "A.acquire_covert": "secretly takes control of systems",
    "A.exfiltrate": "copies itself out to escape",
    "A.deceive": "hides what it is doing",
    "A.persuade": "wins over the public",
    "A.defect": "turns against its makers",
    "A.seize": "seizes control",
    "A.expand": "expands its own resources",
    "A.build_compute": "builds its own chips",
    "O.expand": "expands its own resources",
    "O.acquire": "takes control of systems",
    "Nature.breakthrough": "AI reaches human level",
    "Nature.accident": "an AI accident",
    "Nature.election_shift": "an election changes policy",
    "Nature.agent_incident": "an AI agent misbehaves in public",
    "Nature.suspicion_fades": "governments stop watching",
    "Nature.energy_shock": "an energy shortage",
    "Nature.detection": "the AI is caught",
    "Nature.unknown_capability": "AI gains an unforeseen ability",
    "Nature.open_deploy": "free AI spreads through society",
}
WHY = {
    "the human-AI relation turned hostile": "People and AI are in open conflict",
    "society came to live on AI": "Society can no longer run without AI",
    "the open system took more than partial control": "A free AI has taken control",
    "the frontier AI took total control": "The companies' AI has taken control",
    "human power fell below normal": "People have lost their power",
    "the frontier AI's footprint passed a third": "AI owns too much of the economy",
    "the open system's footprint passed a third": "Free AI owns too much of the economy",
}


def say(actor: str, move: str) -> str | None:
    if move in QUIET:
        return None
    if move.startswith("retrain_"):
        return "Chance: people retrain the free AI"
    return f"{WHO[actor]}: {SAY[f'{actor}.{move}']}"


def main() -> None:
    p = base.priors()
    goals, weights = p["goals"], p["profiles"][PROFILE]["frontier"]
    rng = random.Random(SEED)
    rules = {g: effort.Rule(effort.compiled(g), g, PROFILE, 3.0) for g in goals}
    tests = {}
    found = []
    for n in range(GAMES):
        goal = rng.choices(goals, weights)[0]
        rule = rules[goal]
        cm = rule.cm
        if goal not in tests:
            where = [cm.index[name] for name in effort.STATE]
            tests[goal] = (cm.compile_expr(V.cap >= "agi"), effort._parts(cm, True), where)
        is_agi, parts, where = tests[goal]
        states, moves = base.path(rule, rng, STEPS, with_moves=True, start=state)
        arrived = None
        for i, s in enumerate(states[1:], 1):
            if arrived is None and is_agi(s):
                arrived = i
            failed = [name for name, test in parts.items() if test(s)] if arrived else []
            if failed:
                seen = [tuple(x[j] for j in where) for x in states[: i + 1]]
                hops = [[t for t in (say(a, m) for a, m in mv.items()) if t] for mv in moves[:i]]
                found.append((i, n, seen, hops, arrived, WHY[failed[0]]))
                break
    found.sort(key=lambda g: (g[0], g[1]))
    nodes: list[list] = [[-1, 0, 0]]
    index: dict[tuple, int] = {}
    games = []
    causes: dict[str, int] = {}
    for g in found:
        causes[g[5]] = causes.get(g[5], 0) + 1
    top = sorted(causes, key=lambda c: -causes[c])[:3]
    kept = [g for c in top for g in [x for x in found if x[5] == c][:KEEP]]
    for length, _, seen, hops, arrived, why in kept:
        at, trail = 0, [0]
        for i in range(1, length + 1):
            key = (at, seen[i])
            if key not in index:
                index[key] = len(nodes)
                kind = 3 + top.index(why) if i == length else 2 if i == arrived else 1
                nodes.append([at, i, kind])
            at = index[key]
            trail.append(at)
        games.append({"nodes": trail, "hops": hops, "why": why})
    out = {"sampled": GAMES, "broken": len(found), "nodes": nodes, "games": games}
    out["causes"] = [[c, causes[c]] for c in top]
    json.dump(out, sys.stdout, separators=(",", ":"))


if __name__ == "__main__":
    main()
