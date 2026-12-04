# ruff: noqa: E501  (the page and its drawings are long literal lines)
"""Builds reports/how_we_calculate.html: the two-figure explainer of the method.

An opening section says what model checking is. Figure 1 is a hand-laid state diagram.
Figure 2 is a schematic star map, not data: stars stand for possible states of the world,
brighter near today; thirty-one routes are drawn in the proportions of the real run (v0.9,
100,000 sampled games from today, pessimistic profile: 32% break, 55% end with the AI switched
off, 13% stay in coexistence).

    python scripts/explainer_starmap.py
"""

from __future__ import annotations

import math
import random
from pathlib import Path

OUT = Path(__file__).resolve().parents[1] / "reports" / "how_we_calculate.html"
CX, CY, R = 180.0, 180.0, 172.0
RED, GREEN, GREY = "#ff5a4d", "#4fd58a", "#9aa3b5"
# (angle in degrees, distance as a share of R, colour, label or None): three strong routes
# with their endings named, then nine weak ones
ROUTES = [
    (-38, 0.50, RED, "Open conflict"),
    (158, 0.62, RED, "An AI takes control"),
    (72, 0.74, RED, "Society can't run without AI"),
    (-118, 0.66, RED, "People lose their say"),
    (16, 0.90, GREEN, "Coexistence"),
    (-166, 0.52, GREY, "AI switched off"),
    (-78, 0.42, RED, None),
    (112, 0.46, RED, None),
    (-8, 0.62, RED, None),
    (48, 0.56, RED, None),
    (196, 0.70, RED, None),
    (-100, 0.80, RED, None),
    (-140, 0.92, GREEN, None),
    (-62, 0.93, GREEN, None),
    (126, 0.90, GREEN, None),
    (-60, 0.50, GREY, None),
    (-15, 0.40, GREY, None),
    (-95, 0.56, GREY, None),
    (36, 0.42, GREY, None),
    (95, 0.60, GREY, None),
    (132, 0.38, GREY, None),
    (180, 0.36, GREY, None),
    (212, 0.52, GREY, None),
    (232, 0.40, GREY, None),
    (-128, 0.40, GREY, None),
    (-48, 0.34, GREY, None),
    (20, 0.54, GREY, None),
    (60, 0.36, GREY, None),
    (84, 0.44, GREY, None),
    (146, 0.50, GREY, None),
    (-150, 0.34, GREY, None),
]


def stars(rng: random.Random) -> list[tuple[float, float, float]]:
    out = [(CX, CY, 0.0)]
    for _ in range(950):
        d = rng.random() ** 0.62
        a = rng.random() * 2 * math.pi
        out.append((CX + R * d * math.cos(a), CY + R * d * math.sin(a), d))
    for angle, d, _, _ in ROUTES:  # make sure a star sits where each route ends
        a = math.radians(angle)
        out.append((CX + R * d * math.cos(a), CY + R * d * math.sin(a), d))
    return out


def parents(pts) -> list[int]:
    """Each star links to a near star a little closer to today, so every star has a route."""
    out = [0]
    for i, (x, y, d) in enumerate(pts[1:], 1):
        best, far = 0, 1e9
        for j, (u, v, e) in enumerate(pts):
            if j != i and d - 0.20 <= e <= d - 0.045:
                q = (x - u) ** 2 + (y - v) ** 2
                if q < far:
                    best, far = j, q
        out.append(best)
    return out


def starmap() -> str:
    rng = random.Random(7)
    pts = stars(rng)
    par = parents(pts)
    n = len(pts)
    ends = list(range(n - len(ROUTES), n))
    svg = [
        '<svg viewBox="0 0 360 360" role="img" aria-label="A star map. Today is the bright '
        "star at the centre; stars further out are later possible states of the world and fade "
        "away. Thirty-one routes lead outward from today: ten end in a red star where coexistence "
        "breaks, four in a green star where coexistence lasts, and seventeen in a grey star "
        'where the AI is switched off. The highlighted routes take the colour of their ending">',
        '<defs><radialGradient id="glow"><stop offset="0" stop-color="#fff" stop-opacity=".55"/>'
        '<stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient>'
        '<radialGradient id="sky" r="0.75"><stop offset="0" stop-color="#101a33"/>'
        '<stop offset="1" stop-color="#05070d"/></radialGradient></defs>',
        '<rect width="360" height="360" rx="10" fill="url(#sky)"/>',
    ]
    for k in (0.25, 0.5, 0.75, 1.0):
        svg.append(
            f'<circle cx="{CX}" cy="{CY}" r="{R * k:.0f}" fill="none" stroke="#8fa3d6" '
            f'stroke-opacity="{0.16 * (1.1 - k):.3f}" stroke-width="0.6"/>'
        )
    on: set[int] = set()
    for e in ends:
        i = e
        while i:
            on.add(i)
            i = par[i]
    for i in range(1, n):  # the web of faint links
        x, y, d = pts[i]
        u, v, _ = pts[par[i]]
        fade = max(0.0, 1 - d) ** 1.1
        svg.append(
            f'<line x1="{x:.1f}" y1="{y:.1f}" x2="{u:.1f}" y2="{v:.1f}" stroke="#aebde6" '
            f'stroke-opacity="{0.22 * fade:.3f}" stroke-width="0.5"/>'
        )
    for i in range(1, n):  # the stars: bright near today, fading out
        x, y, d = pts[i]
        fade = max(0.0, 1 - d) ** 0.85
        svg.append(
            f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{0.55 + 1.0 * fade:.2f}" fill="#fff" '
            f'fill-opacity="{0.06 + 0.9 * fade:.2f}"/>'
        )
    labels = []
    for e, (angle, d, colour, label) in zip(ends, ROUTES, strict=True):
        chain = [e]
        while chain[-1]:
            chain.append(par[chain[-1]])
        line = " ".join(f"{pts[i][0]:.1f},{pts[i][1]:.1f}" for i in chain)
        strong = label is not None
        width, alpha = (1.5, 0.95) if strong else (0.9, 0.5)
        stroke = colour
        svg.append(
            f'<polyline points="{line}" fill="none" stroke="{stroke}" stroke-width="{width}" '
            f'stroke-opacity="{alpha}" stroke-linejoin="round"/>'
        )
        if strong:
            for i in chain[1:-1]:
                svg.append(
                    f'<circle cx="{pts[i][0]:.1f}" cy="{pts[i][1]:.1f}" r="1.9" fill="#fff"/>'
                )
        x, y, _ = pts[e]
        if strong:
            svg.append(
                f'<circle cx="{x:.1f}" cy="{y:.1f}" r="9" fill="{colour}" fill-opacity=".25"/>'
            )
        svg.append(
            f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{4.2 if strong else 2.8}" fill="{colour}"'
            + (' stroke="#fff" stroke-width="1"/>' if strong else "/>")
        )
        if strong:
            cls = "end good" if colour == GREEN else "end off" if colour == GREY else "end"
            if label.startswith("Society"):
                lx, ly, anchor = x, y + 20, "middle"
            elif d > 0.8 or math.cos(math.radians(angle)) < 0:
                lx, ly, anchor = min(max(x, 50), 310), y - 13, "middle"
            else:
                lx, ly, anchor = x + 9, y + 3.5, "start"
            labels.append(
                f'<text x="{lx:.1f}" y="{ly:.1f}" text-anchor="{anchor}" class="{cls}">{label}</text>'
            )
    svg.append(f'<circle cx="{CX}" cy="{CY}" r="26" fill="url(#glow)"/>')
    svg.append(f'<circle cx="{CX}" cy="{CY}" r="4.6" fill="#fff"/>')
    svg.append(f'<text x="{CX}" y="{CY + 19}" text-anchor="middle" class="now">Today</text>')
    svg.append('<text x="348" y="350" text-anchor="end" class="hint">further out = later</text>')
    svg += labels
    svg.append("</svg>")
    return "\n".join(svg)


def branch(y: int, lines: list[str], title: str, verdict: str, kind: str) -> str:
    label = "".join(
        f'<text x="52" y="{y - 6 + 17 * k if len(lines) > 1 else y - 6}" class="el">{t}</text>'
        for k, t in enumerate(lines)
    )
    return (
        f'<path d="M44 {y} H162" class="edge" marker-end="url(#ah)"/>{label}'
        f'<rect x="168" y="{y - 22}" width="184" height="44" rx="10" class="st {kind}"/>'
        f'<text x="180" y="{y - 3}" class="sl">{title}</text>'
        f'<text x="180" y="{y + 12}" class="vd {kind}">{verdict}</text>'
    )


def machine() -> str:
    rows = [
        (192, ["all AIs stay aligned"], "Peace lasts through 2032", "GOOD ENDING FOR BOTH", "ok"),
        (
            246,
            ["governments", "switch the AI off"],
            "No advanced AI is left",
            "BAD ENDING FOR AI",
            "off",
        ),
        (300, ["the AI turns hostile"], "Open conflict", "BAD ENDING FOR HUMANS", "bad"),
        (
            354,
            ["hostile AIs", "are developed"],
            "An AI takes control",
            "BAD ENDING FOR HUMANS",
            "bad",
        ),
        (
            408,
            ["people hand AI", "the keys to everything"],
            "Society can't run without AI",
            "BAD ENDING FOR HUMANS",
            "bad",
        ),
    ]
    return (
        '<svg viewBox="0 0 360 438" role="img" aria-label="A state diagram. Today, AI is less '
        "capable than people. Companies race and a breakthrough makes AI as capable as people. "
        "From there five things can happen: all AIs stay aligned and peace lasts through 2032, "
        "a good ending for both; governments switch the AI off, a bad ending for AI; or a bad "
        "ending for humans, because the AI turns hostile, "
        "hostile AIs are developed and one takes control, "
        'or people hand AI the keys to everything">'
        '<defs><marker id="ah" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="6.5" '
        'markerHeight="6.5" orient="auto"><path d="M0 0 L8 4 L0 8 z" class="ahd"/></marker></defs>'
        '<path d="M44 52 V98" class="edge" marker-end="url(#ah)"/>'
        '<path d="M44 144 V408" class="edge"/>'
        '<rect x="16" y="8" width="196" height="44" rx="10" class="st"/>'
        '<text x="30" y="27" class="sl">Today</text>'
        '<text x="30" y="42" class="sd">AI is less capable than people</text>'
        '<text x="54" y="72" class="el">AI companies race ahead,</text>'
        '<text x="54" y="85" class="el">then a breakthrough</text>'
        '<rect x="16" y="100" width="236" height="44" rx="10" class="st hub"/>'
        '<text x="30" y="119" class="sl">AI becomes as capable as people</text>'
        '<text x="30" y="134" class="sd">from here the claim is checked every turn</text>'
        + "".join(branch(*row) for row in rows)
        + "</svg>"
    )


PAGE = """<title>How We Calculate</title>
<meta name="claude:viewport-fit-sides" content="cover">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&family=Space+Grotesk:wght@500;600&display=swap">
<style>
/* layout: one column, two figures. Figure 1 is a trunk with five labelled branches; figure 2 is a star map on a night sky */
:root { --bg:#f6f7fa; --fg:#131722; --fg2:#566074; --line:#cfd4de; --card:#ffffff; --node:#f6f7fa; --ok:#16794a; --bad:#bf3b26; --off:#6a7385;
  --display:"Space Grotesk","Inter",system-ui,sans-serif; --body:"Inter",system-ui,-apple-system,"Segoe UI",sans-serif; }
@media (prefers-color-scheme: dark) { :root:not([data-theme="light"]) { --bg:#0e1118; --fg:#eceef3; --fg2:#a3acbc; --line:#333a48; --card:#161a23; --node:#1d222d; --ok:#4fd58a; --bad:#ff6a57; --off:#9aa3b5; color-scheme:dark } }
:root[data-theme="dark"] { --bg:#0e1118; --fg:#eceef3; --fg2:#a3acbc; --line:#333a48; --card:#161a23; --node:#1d222d; --ok:#4fd58a; --bad:#ff6a57; --off:#9aa3b5; color-scheme:dark }
body { background:var(--bg); color:var(--fg); font:15px/1.45 var(--body); }
main { max-width:520px; margin:0 auto; padding-block:14px 20px; padding-left:max(16px, env(safe-area-inset-left, 0px)); padding-right:max(16px, env(safe-area-inset-right, 0px)); display:grid; gap:14px; }
h1 { font:600 22px/1.15 var(--display); margin:0; text-wrap:balance; }
figure { margin:0; background:var(--card); border:1px solid var(--line); border-radius:14px; padding:14px; display:grid; gap:10px; min-width:0; }
h2 { font:600 16px/1.25 var(--display); margin:0; }
figcaption { color:var(--fg2); font-size:14px; }
.claim { display:grid; gap:2px; padding:10px 12px; border-radius:10px; background:var(--node); }
.claim span { font:600 10.5px/1 var(--body); letter-spacing:.09em; text-transform:uppercase; color:var(--fg2); }
.claim b { font:500 16px/1.25 var(--display); }
svg { display:block; width:100%; height:auto; }
svg text { font-family:var(--body); fill:var(--fg); }
svg .edge { fill:none; stroke:var(--fg2); stroke-width:1.2; } svg .ahd { fill:var(--fg2); }
svg .st { fill:var(--node); stroke:var(--line); stroke-width:1; }
svg .st.hub { stroke:var(--fg); stroke-width:1.4; }
svg .st.ok { fill:color-mix(in srgb, var(--ok) 13%, var(--card)); stroke:var(--ok); }
svg .st.bad { fill:color-mix(in srgb, var(--bad) 13%, var(--card)); stroke:var(--bad); }
svg .st.off { fill:var(--node); stroke:var(--off); stroke-dasharray:4 3; }
svg text.sl { font:600 11.5px var(--display); } svg text.sd { font-size:9.5px; fill:var(--fg2); }
svg text.el { font-size:9.5px; font-style:italic; fill:var(--fg2); }
svg text.vd { font-size:8.5px; font-weight:600; letter-spacing:.07em; }
svg text.vd.ok { fill:var(--ok); } svg text.vd.bad { fill:var(--bad); } svg text.vd.off { fill:var(--off); }
svg text.now { font:600 11px var(--display); fill:#fff; } svg text.end { font:600 10px var(--body); fill:#ffd9d4; } svg text.end.good { fill:#c9f5dc; } svg text.end.off { fill:#d5dbe8; } svg text.hint { font-size:8.5px; fill:#8f9bb8; }
.intro { display:grid; gap:8px; }
.intro ol { margin:0; padding-left:22px; display:grid; gap:6px; }
.intro li b, .catch b { font-weight:600; }
.catch { margin:0; padding:10px 12px; border-radius:10px; background:var(--card); border:1px solid var(--line); }
.catch sup { font-size:.7em; }
.count { display:grid; gap:6px; }
.dots { display:flex; gap:4px; flex-wrap:wrap; align-items:center; }
.dots i { width:9px; height:9px; border-radius:50%; display:block; }
.dots span { font-size:13px; color:var(--fg2); flex-basis:100%; }
.r { background:#ff5a4d; } .g { background:#4fd58a; } .x { background:#9aa3b5; }
.count p { margin:0; } .count b { font:600 22px/1 var(--display); }
.key { display:flex; flex-wrap:wrap; gap:2px 14px; font-size:13px; color:var(--fg2); }
.key i { display:inline-block; width:10px; height:10px; border-radius:50%; margin-right:6px; }
</style>
<main>
  <h1>How likely is it that humans and AI cannot coexist by 2032?</h1>

  <section class="intro">
    <p class="catch"><b>The catch.</b> We test a claim on a model of the world: a set of dials, players and rules. That model has more than 10<sup>36</sup> possible states: a 1 followed by 36 zeros. No computer can visit them all, so we do not test every route. We sample 100,000 of them and count.</p>
  </section>

  <figure>
    <h2>1 · A toy example</h2>
    <div class="claim"><span>The claim we test</span><b>“People and AI live together peacefully.”</b></div>
    __MACHINE__
  </figure>

  <figure>
    <h2>2 · How we measure the chance</h2>
    __STARMAP__
    <div class="key"><span><i class="r"></i>bad ending for humans</span><span><i class="g"></i>coexistence lasts</span><span><i class="x"></i>AI switched off</span></div>
    <div class="count">
      <div class="dots"><i class="r"></i><i class="r"></i><i class="r"></i><i class="r"></i><i class="r"></i><i class="r"></i><i class="r"></i><i class="r"></i><i class="r"></i><i class="r"></i><i class="g"></i><i class="g"></i><i class="g"></i><i class="g"></i><i class="x"></i><i class="x"></i><i class="x"></i><i class="x"></i><i class="x"></i><i class="x"></i><i class="x"></i><i class="x"></i><i class="x"></i><i class="x"></i><i class="x"></i><i class="x"></i><i class="x"></i><i class="x"></i><i class="x"></i><i class="x"></i><i class="x"></i><span>10 of these 31 routes end red</span></div>
      <p><b>32%</b> in the real run: 32,200 of 100,000 routes end red. About 13% end in lasting coexistence and 55% with the AI switched off.</p>
    </div>
    <figcaption>Every star is a possible state of the world, and today is the bright one in the middle. The computer plays the game forward from today again and again, each time taking a different route through the stars. We count how many routes end at a red star. This picture is a sketch of the idea: thirty-one routes in the proportions of the real run.</figcaption>
  </figure>
</main>
"""


def main() -> None:
    OUT.write_text(PAGE.replace("__MACHINE__", machine()).replace("__STARMAP__", starmap()))


if __name__ == "__main__":
    main()
