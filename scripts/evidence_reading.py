"""Combine the two scorers' cards of one batch of a reading round into level readings
(research/evidence/readings.json is the protocol, registered before any card was collected).

    PYTHONPATH=. python scripts/evidence_reading.py research/evidence/readings/2025-01/batch1

Reads ``cards.json``, ``scores_1.json`` and ``scores_2.json`` and writes ``result.json``.
Fixed here before any score of a reading round was read: a card counts for the level both
scorers choose; a card on which they differ, or that either marks "none", is flagged and left
out; a card's event is the collector's label with case and spacing normalised; one actor
counts for at most three events per level; the reading is the level with the highest total,
uncertain when it holds under 60% of the top two levels' totals. By the amendments of
2026-11-29 in readings.json, a level's total counts standing events only (the rest is its
"direction") and the events the owner excluded are left out.
"""

from __future__ import annotations

import json
import sys
from collections import defaultdict
from pathlib import Path

PARTS = ("directness", "power", "reach", "reasoning", "corroboration")
CAP, SHARE = 3, 0.6


def combine(folder: Path) -> dict:
    root = next(p for p in folder.parents if (p / "readings.json").exists())
    protocol = json.loads((root / "readings.json").read_text(encoding="utf-8"))
    spec = {v["variable"]: v for v in protocol["variables"]}
    cards = json.loads((folder / "cards.json").read_text(encoding="utf-8"))
    one, two = (
        {s["id"]: s for s in json.loads((folder / f"scores_{n}.json").read_text(encoding="utf-8"))}
        for n in (1, 2)
    )
    out = []
    for c in cards:
        a, b = one[c["id"]], two[c["id"]]
        # "no level" marks a card that supports no level. "none" is a real level of some
        # variables (regulation strictness, oversight); elsewhere it means the same as
        # "no level" (the first scorers were asked to write "none" for both).
        for s in (a, b):
            if s["level"] == "not safeguarded":  # the level's name before 2026-11-29
                s["level"] = "non-safeguarded"
            if s["level"] == "no level" or s["level"] not in spec[c["variable"]]["levels"]:
                s["level"] = None
        totals = [sum(s[p] for p in PARTS) for s in (a, b)]
        flags = []
        if a["level"] != b["level"]:
            flags.append(f"the scorers choose different levels ({a['level']}, {b['level']})")
        elif a["level"] is None:
            flags.append("both scorers: supports no level")
        elif a["level"] != c["level"]:
            flags.append(f"both scorers choose {a['level']}, the collector {c['level']}")
        if abs(totals[0] - totals[1]) >= 3:
            flags.append(f"totals differ by {abs(totals[0] - totals[1])}")
        flags += [f"{p} differs by {abs(a[p] - b[p])}" for p in PARTS if abs(a[p] - b[p]) >= 2]
        agreed = a["level"] if a["level"] == b["level"] else None
        out.append(
            {**c, "level": agreed, "collector_level": c["level"], "score": sum(totals) / 2}
            | {"event": " ".join(c["event"].lower().split()), "flags": flags}
            | {"scores": [{p: s[p] for p in PARTS} | {"level": s["level"]} for s in (a, b)]}
            | {"reasons": [s["reasons"] for s in (a, b)]}
        )
    readings = []
    by_id = {c["id"]: c for c in out}
    amended = protocol.get("amendments", [])
    standing_only = any("standing evidence only" in a for a in amended)
    excluded: dict[str, list[str]] = {}
    for a in amended:
        for name, events in a.get("excluded_events", {}).items():
            excluded.setdefault(name, []).extend(events)
    for name in dict.fromkeys(c["variable"] for c in cards):
        levels = {}
        for level in spec[name]["levels"]:
            events: dict[str, dict] = {}
            mine = [c for c in out if c["variable"] == name and c["level"] == level]
            for c in sorted(mine, key=lambda c: -c["score"]):
                e = events.setdefault(c["event"], {"event": c["event"], "score": c["score"]})
                e.setdefault("actor", c["actor"])
                e.setdefault("cards", []).append(c["id"])
            seen: dict[str, int] = defaultdict(int)
            for e in sorted(events.values(), key=lambda e: -e["score"]):
                seen[e["actor"]] += 1
                e["counted"] = seen[e["actor"]] <= CAP
            for e in events.values():
                # standing evidence: one of the event's cards has directness 2 or more from
                # both scorers; anything else shows direction only (amendment of 2026-11-29)
                e["standing"] = any(
                    min(s["directness"] for s in by_id[i]["scores"]) >= 2 for i in e["cards"]
                )
                e["excluded"] = e["event"] in excluded.get(name, [])
            use = [e for e in events.values() if e["counted"] and not e["excluded"]]
            total = sum(e["score"] for e in use if e["standing"] or not standing_only)
            direction = sum(e["score"] for e in use if not e["standing"]) if standing_only else 0
            levels[level] = {"total": total, "direction": direction} | {
                "events": list(events.values())
            }
        ranked = sorted(levels, key=lambda k: -levels[k]["total"])
        top, second = ranked[0], ranked[1]
        both = levels[top]["total"] + levels[second]["total"]
        share = levels[top]["total"] / both if both else None
        row = {"variable": name, "name": spec[name]["name"], "levels": levels}
        row |= {"reading": top if both else None, "share_of_top_two": share}
        row |= {"uncertain": bool(both) and share < SHARE, "runner_up": second if both else None}
        row |= {"s0_of_record": spec[name]["s0_of_record"], "rules": spec[name]["rules"]}
        readings.append(row)
    flagged = [c["id"] for c in out if c["flags"]]
    return {"round": folder.parent.name, "batch": folder.name, "readings": readings} | {
        "cards": out,
        "flagged": flagged,
    }


def main() -> None:
    folder = Path(sys.argv[1])
    got = combine(folder)
    (folder / "result.json").write_text(json.dumps(got, indent=1, ensure_ascii=False) + "\n")
    for r in got["readings"]:
        totals = ", ".join(f"{k} {v['total']:.1f}" for k, v in r["levels"].items())
        mark = " (uncertain, runner-up " + str(r["runner_up"]) + ")" if r["uncertain"] else ""
        print(f"{r['variable']}: {r['reading']}{mark} | {totals} | of record: {r['s0_of_record']}")
    print(f"{len(got['flagged'])} of {len(got['cards'])} cards flagged")


if __name__ == "__main__":
    main()
