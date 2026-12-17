"""Combine an update round of readings with the round before it (research/evidence/readings.json,
amendment of 2026-12-16): for every variable, the new cards and both scorers' scores of the
update round's ``batch1`` are joined with the cards and scores of the variable's last batch in
the earlier round, and scripts/evidence_reading.py reads the level from all of them.

    PYTHONPATH=. python scripts/evidence_update_round.py 2026-12 2026-11

Writes ``readings/<update>/combined/`` (cards, scores, result). A new card's id gets the
round as a suffix, so that it cannot collide with an earlier card's.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

from scripts.evidence_reading import combine

ROOT = Path(__file__).resolve().parents[1] / "research" / "evidence" / "readings"


def load(path: Path) -> list:
    return json.loads(path.read_text(encoding="utf-8"))


def last_batches(earlier: Path) -> dict[str, Path]:
    """The folder that holds each variable's last scored batch of the earlier round."""
    out: dict[str, Path] = {}
    for folder in sorted(earlier.glob("batch*")):
        if (folder / "result.json").exists():
            for card in load(folder / "cards.json"):
                out[card["variable"]] = folder
    return out


def main() -> None:
    update, earlier = ROOT / sys.argv[1], ROOT / sys.argv[2]
    new = update / "batch1"
    tag = f"@{sys.argv[1]}"
    cards = [c | {"id": c["id"] + tag, "round": sys.argv[1]} for c in load(new / "cards.json")]
    scores = {
        n: [s | {"id": s["id"] + tag} for s in load(new / f"scores_{n}.json")] for n in (1, 2)
    }
    for variable, folder in last_batches(earlier).items():
        ids = set()
        for card in load(folder / "cards.json"):
            if card["variable"] == variable:
                level = card["level"]
                card["level"] = "non-safeguarded" if level == "not safeguarded" else level
                cards.append(card | {"round": sys.argv[2]})
                ids.add(card["id"])
        for n in (1, 2):
            scores[n] += [s for s in load(folder / f"scores_{n}.json") if s["id"] in ids]
    out = update / "combined"
    out.mkdir(exist_ok=True)
    dump = {"indent": 1, "ensure_ascii": False}
    (out / "cards.json").write_text(json.dumps(cards, **dump) + "\n", encoding="utf-8")
    for n in (1, 2):
        (out / f"scores_{n}.json").write_text(
            json.dumps(scores[n], **dump) + "\n", encoding="utf-8"
        )
    got = combine(out)
    (out / "result.json").write_text(json.dumps(got, **dump) + "\n", encoding="utf-8")
    for r in got["readings"]:
        totals = ", ".join(f"{k} {v['total']:.1f}" for k, v in r["levels"].items())
        mark = f" (uncertain, runner-up {r['runner_up']})" if r["uncertain"] else ""
        print(f"{r['variable']}: {r['reading']}{mark} | {totals}")


if __name__ == "__main__":
    main()
