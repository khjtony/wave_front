"""The fade and onset estimates of the suspicion study (plan.md section 4, steps 4 and 5).

Reads the coded episodes of episodes.json, applies the conventions registered there before
any estimate was computed, writes each episode's outcome back into episodes.json and the
estimates into estimate.json. Run from the repository root:

    PYTHONPATH=. .venv/bin/python research/evidence/studies/suspicion/estimate.py

A step is two months. An episode is "suspected" from its first official act until the end
of its first quiet window of W months (its last act plus W), or until the end of
observation (censored). Fade chance per step = faded spells / steps at risk.
"""

from __future__ import annotations

import json
import math
import random
from datetime import date, timedelta
from pathlib import Path

HERE = Path(__file__).resolve().parent
WINDOWS = (6, 12, 18)
MONTH = 30.4375  # days
END = date(2026, 11, 30)  # end of observation
CAP_MONTHS = 96  # follow-up cap of an analogue (registered convention)
DEPLOY = {"primary": date(2025, 1, 23), "later": date(2025, 7, 17)}  # cards A-01, A-02
ALPHA = 0.05
BOOT = 2000
SEED = 20261201


def d(s: str) -> date:
    return date.fromisoformat(s)


def months(a: date, b: date) -> float:
    return (b - a).days / MONTH


def plus(a: date, m: float) -> date:
    return a + timedelta(days=round(m * MONTH))


# --- exact interval for d events in n (real) trials: Clopper-Pearson via the beta function --


def _betacf(a: float, b: float, x: float) -> float:
    qab, qap, qam = a + b, a + 1.0, a - 1.0
    c, dd = 1.0, 1.0 - qab * x / qap
    dd = 1.0 / (dd if abs(dd) > 1e-300 else 1e-300)
    h = dd
    for m in range(1, 400):
        m2 = 2 * m
        aa = m * (b - m) * x / ((qam + m2) * (a + m2))
        dd = 1.0 + aa * dd
        dd = 1.0 / (dd if abs(dd) > 1e-300 else 1e-300)
        c = 1.0 + aa / c if abs(1.0 + aa / c) > 1e-300 else 1e-300
        h *= dd * c
        aa = -(a + m) * (qab + m) * x / ((a + m2) * (qap + m2))
        dd = 1.0 + aa * dd
        dd = 1.0 / (dd if abs(dd) > 1e-300 else 1e-300)
        c = 1.0 + aa / c if abs(1.0 + aa / c) > 1e-300 else 1e-300
        delta = dd * c
        h *= delta
        if abs(delta - 1.0) < 1e-12:
            break
    return h


def betainc(a: float, b: float, x: float) -> float:
    """Regularized incomplete beta I_x(a, b)."""
    if x <= 0:
        return 0.0
    if x >= 1:
        return 1.0
    lbt = math.lgamma(a + b) - math.lgamma(a) - math.lgamma(b) + a * math.log(x)
    lbt += b * math.log(1 - x)
    if x < (a + 1) / (a + b + 2):
        return math.exp(lbt) * _betacf(a, b, x) / a
    return 1.0 - math.exp(lbt) * _betacf(b, a, 1 - x) / b


def betaq(p: float, a: float, b: float) -> float:
    lo, hi = 0.0, 1.0
    for _ in range(200):
        mid = (lo + hi) / 2
        if betainc(a, b, mid) < p:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def clopper_pearson(k: int, n: float) -> tuple[float, float]:
    low = 0.0 if k == 0 else betaq(ALPHA / 2, k, n - k + 1)
    high = 1.0 if k >= n else betaq(1 - ALPHA / 2, k + 1, n - k)
    return low, high


# --- spells -------------------------------------------------------------------------------


def allowed(act: dict, reading: str) -> bool:
    return act["reading"] == "strict" or (reading == "loose" and act["reading"] == "loose")


def spells(ep: dict, w: int, reading: str = "strict", variant: str = "primary") -> list[dict]:
    """The spells of suspicion of one episode under quiet window ``w`` months.

    variant: "primary" (open proceedings count as continuing acts), "dated" (dated acts only),
    "span" (primary, but a faded spell ends at its last act, without the window)."""
    acts = [a for a in ep["acts"] if allowed(a, reading)]
    if not acts:
        return []
    trigger = min(d(a["date"]) for a in acts if a["cites_real_incident"])
    end = END if ep["body"] == "A" else min(END, plus(trigger, CAP_MONTHS))
    segs = [(d(a["date"]), d(a["date"]), a["cites_real_incident"]) for a in acts]
    if variant != "dated":
        segs += [(d(p["from"]), d(p["to"]), True) for p in ep["open_proceedings"]]
    segs = sorted((s, min(e, end), c) for s, e, c in segs if s <= end)
    out, cur = [], None
    for s, e, cites in segs:
        if cur is not None and months(cur["last"], s) >= w:
            cur.update(faded=True, end=plus(cur["last"], w))
            out.append(cur)
            cur = None
        if cur is None:
            if not cites:  # an onset needs an act that cites a real incident
                continue
            cur = {"start": s, "last": e}
        else:
            cur["last"] = max(cur["last"], e)
    if cur is not None:
        if plus(cur["last"], w) <= end:
            cur.update(faded=True, end=plus(cur["last"], w))
        else:
            cur.update(faded=False, end=end)
        out.append(cur)
    for sp in out:
        if variant == "span" and sp["faded"]:
            sp["end"] = sp["last"]
        sp["months"] = round(months(sp["start"], sp["end"]), 2)
        sp["steps"] = round(sp["months"] / 2, 3)
    return out


def summarise(sps: list[dict]) -> dict:
    k = sum(s["faded"] for s in sps)
    n = sum(s["steps"] for s in sps)
    low, high = clopper_pearson(k, n) if n > 0 else (0.0, 1.0)
    return {
        "spells": len(sps),
        "faded": k,
        "steps_at_risk": round(n, 2),
        "point": round(k / n, 4) if n else None,
        "cp_low": round(low, 4),
        "cp_high": round(high, 4),
        "rate_based": round(1 - math.exp(-k / n), 4) if n else None,
    }


def bootstrap(per_episode: list[list[dict]]) -> tuple[float, float]:
    rng = random.Random(SEED)
    vals = []
    for _ in range(BOOT):
        pick = [per_episode[rng.randrange(len(per_episode))] for _ in per_episode]
        k = sum(s["faded"] for sps in pick for s in sps)
        n = sum(s["steps"] for sps in pick for s in sps)
        vals.append(k / n if n else 0.0)
    vals.sort()
    return vals[int(0.025 * BOOT)], vals[int(0.975 * BOOT) - 1]


def fade_table(episodes: list[dict], variant: str = "primary") -> dict:
    a1 = next(e for e in episodes if e["id"] == "A1")
    a2 = next(e for e in episodes if e["id"] == "A2")
    bs = [e for e in episodes if e["body"] == "B"]
    groups = {
        "A core, strict": [(a1, "strict")],
        "A core, loose": [(a1, "loose")],
        "A wide, strict": [(a2, "strict")],
        "A wide, loose": [(a2, "loose")],
        "B": [(e, "strict") for e in bs],
        "B without B13 (search blocked)": [(e, "strict") for e in bs if e["id"] != "B13"],
        "A with B (A core, strict)": [(a1, "strict")] + [(e, "strict") for e in bs],
    }
    table = {}
    for w in WINDOWS:
        row = {}
        for name, members in groups.items():
            per = [spells(e, w, r, variant) for e, r in members]
            s = summarise([x for sps in per for x in sps])
            if len(members) > 1:
                bl, bh = bootstrap(per)
                s.update(boot_low=round(bl, 4), boot_high=round(bh, 4))
                s.update(
                    low=min(s["cp_low"], s["boot_low"]), high=max(s["cp_high"], s["boot_high"])
                )
            else:
                s.update(low=s["cp_low"], high=s["cp_high"])
            row[name] = s
        table[f"{w} months"] = row
    return table


def onset(a1: dict, w: int, reading: str, start: date) -> dict:
    """Onsets of core AI suspicion per step in which suspicion was not already raised."""
    sps = spells(a1, w, reading)
    raised = [(sp["start"], sp["end"] if sp["faded"] else END) for sp in sps]
    not_raised, t = 0.0, start
    for s, e in raised:
        if s > t:
            not_raised += months(t, min(s, END))
        t = max(t, e)
    if t < END:
        not_raised += months(t, END)
    k = sum(1 for s, _ in raised if start <= s <= END)
    n = not_raised / 2
    low, high = clopper_pearson(k, n)
    return {
        "onsets": k,
        "onset_dates": [s.isoformat() for s, _ in raised if start <= s <= END],
        "steps_not_raised": round(n, 2),
        "point": round(k / n, 4),
        "low": round(low, 4),
        "high": round(high, 4),
    }


def outcome(ep: dict) -> dict:
    res = {}
    for w in WINDOWS:
        for reading in ("strict", "loose") if ep["body"] == "A" else ("strict",):
            sps = spells(ep, w, reading)
            key = f"{w} months" + (f", {reading}" if ep["body"] == "A" else "")
            res[key] = [
                {
                    "from": s["start"].isoformat(),
                    "last_act": s["last"].isoformat(),
                    "to": s["end"].isoformat(),
                    "outcome": "faded" if s["faded"] else "open (censored)",
                    "months": s["months"],
                }
                for s in sps
            ]
    return res


def main() -> None:
    doc = json.loads((HERE / "episodes.json").read_text(encoding="utf-8"))
    eps = doc["episodes"]
    for ep in eps:
        ep["outcome"] = outcome(ep)
        acts = [d(a["date"]) for a in ep["acts"] if a["reading"] == "strict"]
        first = min(acts)
        end = END if ep["body"] == "A" else min(END, plus(first, CAP_MONTHS))
        ep["trigger_date"] = first.isoformat()
        ep["observed_to"] = end.isoformat()
        ep["months_observed"] = round(months(first, end), 1)
    (HERE / "episodes.json").write_text(json.dumps(doc, ensure_ascii=False, indent=1) + "\n")

    a1 = next(e for e in eps if e["id"] == "A1")
    est = {
        "study": "research/evidence/studies/suspicion/plan.md",
        "computed_by": "research/evidence/studies/suspicion/estimate.py",
        "conventions": "episodes.json, section 'conventions' (registered before any estimate)",
        "fade": {
            "definition": "faded spells / two-month steps at risk; a spell runs from its first "
            "official act to its last act plus the quiet window (faded) or to the end of "
            "observation (censored); open proceedings count as continuing acts",
            "interval": "95%: Clopper-Pearson with each step a trial (real-valued n), and a "
            "percentile bootstrap over episodes (2,000 draws); 'low' and 'high' are the "
            "wider of the two",
            "by_window": fade_table(eps, "primary"),
            "sensitivity_dated_acts_only": fade_table(eps, "dated"),
            "sensitivity_active_span": {
                "note": "a faded spell ends at its last act, not after the window: how long "
                "official attention stays active. 'rate_based' (1 - exp(-faded/steps)) is the "
                "comparable per-step chance; 'point' can exceed 1",
                "table": fade_table(eps, "span"),
            },
        },
        "onset": {
            "definition": "onset events of core AI suspicion (an official act citing a real "
            "incident when suspicion is not already raised) from the start of wide agent "
            "deployment to 30 November 2026, per two-month step in which suspicion was not "
            "already raised; Clopper-Pearson 95%",
            "start_of_wide_agent_deployment": {
                "primary": "2025-01-23 (card A-01: the first agent product of a frontier AI "
                "company acting on outside websites)",
                "later": "2025-07-17 (card A-02: agents opened to the main paid tiers)",
            },
            "by_window": {
                f"{w} months": {
                    reading: {k: onset(a1, w, reading, s) for k, s in DEPLOY.items()}
                    for reading in ("strict", "loose")
                }
                for w in WINDOWS
            },
        },
    }
    old = HERE / "estimate.json"
    if old.exists():
        prev = json.loads(old.read_text(encoding="utf-8"))
        for key in ("implied", "published_measurement", "weights", "summary"):
            if key in prev:
                est[key] = prev[key]
    old.write_text(json.dumps(est, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    for w in WINDOWS:
        r = est["fade"]["by_window"][f"{w} months"]
        o = est["onset"]["by_window"][f"{w} months"]["strict"]["primary"]
        print(
            w,
            {
                k: (v["faded"], v["steps_at_risk"], v["point"], v["low"], v["high"])
                for k, v in r.items()
            },
        )
        print("  onset", o)


if __name__ == "__main__":
    main()
