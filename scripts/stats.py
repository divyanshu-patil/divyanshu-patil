#!/usr/bin/env python3
"""Draws assets/readme/stats.svg and btn-views.svg from live data. Stdlib only; run daily by .github/workflows/stats.yml.

    GH_TOKEN=$(gh auth token) python3 scripts/stats.py
    python3 scripts/stats.py --test
"""
import json, os, sys, urllib.request
from collections import Counter
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
USER = "divyanshu-patil"
INK, RED, AMBER, CREAM, SKY = "#15100E", "#FF5A26", "#FFC928", "#FFF0D9", "#AFD3FF"
GLYPHS = json.loads((ROOT / "scripts/glyphs.json").read_text())


def width(s, size, font="body", track=0):
    return sum(GLYPHS[font][c][0] + track for c in s) * size / 1000


def text(s, x, y, size, fill=INK, font="body", anchor="start", track=0):
    """Text as outlines, so it looks the same on every machine without loading a font."""
    x -= {"start": 0, "middle": .5, "end": 1}[anchor] * width(s, size, font, track)
    out, pen = [], 0
    for c in s:
        adv, d = GLYPHS[font][c]
        if d:
            out.append(f'<path transform="translate({pen} 0)" d="{d}"/>')
        pen += adv + track
    return f'<g fill="{fill}" transform="translate({x:.1f} {y}) scale({size / 1000})">{"".join(out)}</g>'


QUERY = """{
 merged: search(type: ISSUE, query: "author:%s is:pr is:merged is:public") { issueCount }
 user(login: "%s") {
  contributionsCollection { contributionCalendar { totalContributions weeks { contributionDays { date contributionCount } } } }
  repositories(first: 100, ownerAffiliations: OWNER, isFork: false, privacy: PUBLIC) {
   nodes { languages(first: 10, orderBy: {field: SIZE, direction: DESC}) { edges { size node { name } } } } } } }""" % (USER, USER)


def fetch():
    req = urllib.request.Request("https://api.github.com/graphql", json.dumps({"query": QUERY}).encode(),
                                 {"Authorization": "bearer " + os.environ["GH_TOKEN"], "User-Agent": "readme-stats"})
    with urllib.request.urlopen(req, timeout=30) as r:
        body = json.load(r)
    if body.get("errors"):
        sys.exit(f"GitHub API error: {body['errors']}")  # keep yesterday's SVG rather than draw a broken one
    return body["data"]


def longest_streak(counts):
    best = run = 0
    for c in counts:
        run = run + 1 if c else 0
        best = max(best, run)
    return best


CAT = f"""<g class="flip"><g class="bob" fill="{INK}" stroke="{INK}" stroke-linecap="round">
<path class="tail" d="M-25 -27C-40 -30 -41 -46 -33 -55" fill="none" stroke-width="6"/>
<g stroke-width="8"><path class="leg a" d="M-19 -18V-3"/><path class="leg b" d="M-12 -18V-3"/><path class="leg b" d="M13 -18V-3"/><path class="leg a" d="M20 -18V-3"/></g>
<rect x="-32" y="-40" width="62" height="29" rx="14.5" stroke="none"/>
<path d="M14 -54L15 -72L27 -63H36L48 -72L49 -54C51 -38 43 -31 31.5 -31C20 -31 12 -38 14 -54Z" stroke-width="2" stroke-linejoin="round"/>
<g class="eyes" fill="{AMBER}" stroke="none"><circle cx="27" cy="-50" r="5.5"/><circle cx="41" cy="-50" r="5.5"/><g fill="{INK}"><ellipse cx="28.5" cy="-50" rx="1.8" ry="3.6"/><ellipse cx="42.5" cy="-50" rx="1.8" ry="3.6"/></g></g>
</g></g>"""


def render(data):
    cal = data["user"]["contributionsCollection"]["contributionCalendar"]
    weeks = [w["contributionDays"] for w in cal["weeks"]]
    days = [d["contributionCount"] for w in weeks for d in w]
    totals = [sum(d["contributionCount"] for d in w) for w in weeks]
    langs = Counter()
    for repo in data["user"]["repositories"]["nodes"]:
        for e in repo["languages"]["edges"]:
            langs[e["node"]["name"]] += e["size"]

    o = [text("The last 12 months", 56, 76, 40, font="display"),
         text("One bar per week, square-root scale", 1144, 74, 20, font="body", anchor="end")]
    facts = [(f'{cal["totalContributions"]:,}', "contributions"), (f'{data["merged"]["issueCount"]:,}', "public PRs merged, ever"),
             (f"{longest_streak(days)}", "days, longest streak"), (f"{sum(map(bool, days))}", "active days")]
    for i, (n, label) in enumerate(facts):
        x = 56 + i * 280
        o += [text(n, x, 184, 104, RED if i == 0 else INK, "display"), text(label, x + 2, 218, 22)]

    # One roof per week. Square-root scale so quiet weeks stay visible next to the busiest one.
    base, left, step = 520, 56, 1088 / len(weeks)
    peak = max(totals) ** .5 or 1
    tops = [base - 6 - 214 * t ** .5 / peak for t in totals]
    month = None
    for i, (w, top) in enumerate(zip(weeks, tops)):
        x, last = left + i * step, i == len(weeks) - 1
        o.append(f'<rect x="{x:.1f}" y="{top:.1f}" width="{step - 3:.1f}" height="{base - top:.1f}" rx="3" fill="{AMBER if last else RED}"/>')
        m = date.fromisoformat(w[0]["date"])
        if m.month != month and i < len(weeks) - 2:
            if month is not None:
                o.append(text(m.strftime("%b"), x, base + 30, 20))
            month = m.month
    # The cat stands on the tallest roof under its feet, so it never sinks into a neighbour.
    feet = [(left + i * step + step / 2, min(tops[max(0, i - 2):i + 3])) for i in range(len(tops))]
    n = len(feet) - 1
    walk = [(i / n * 48, p) for i, p in enumerate(feet)] + [(52 + i / n * 48, p) for i, p in enumerate(reversed(feet))]
    frames = "".join(f"{t:.2f}%{{transform:translate({x:.1f}px,{y:.1f}px)}}" for t, (x, y) in walk)

    top5 = langs.most_common(5)
    total = sum(langs.values()) or 1
    shares = top5 + [("Other", total - sum(v for _, v in top5))]
    x, lx = 56, 56
    bar, colors = [], [RED, INK, AMBER, SKY, "#A8512F", "#D9C4A3"]
    for (name, v), c in zip(shares, colors):
        w = 1088 * v / total
        bar.append(f'<rect x="{x:.1f}" y="594" width="{w:.1f}" height="22" fill="{c}"/>')
        label = f"{name} {v / total:.0%}"
        o += [f'<circle cx="{lx + 8}" cy="649" r="8" fill="{c}"/>', text(label, lx + 24, 656, 21)]
        x, lx = x + w, lx + 24 + width(label, 21) + 34
    o.append(f'<clipPath id="pill"><rect x="56" y="594" width="1088" height="22" rx="11"/></clipPath><g clip-path="url(#pill)">{"".join(bar)}</g>')

    fx, fy = feet[-1]
    desc = ", ".join(f"{a} {b}" for a, b in facts)
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="696" viewBox="0 0 1200 696" role="img" aria-labelledby="t d">
<title id="t">GitHub stats for {USER}</title><desc id="d">{desc}. A cat walks along a bar chart of weekly contributions.</desc>
<style>
.walk{{animation:walk 64s linear infinite}}.flip{{animation:flip 64s step-end infinite}}
.bob{{animation:bob .32s ease-in-out infinite alternate}}.leg{{transform-box:fill-box;transform-origin:50% 0}}
.a{{animation:leg .64s ease-in-out infinite alternate}}.b{{animation:leg .64s ease-in-out -.64s infinite alternate}}
.tail{{transform-origin:-25px -27px;animation:tail 1.6s ease-in-out infinite alternate}}
.eyes{{transform-origin:0 -50px;animation:blink 4.7s infinite}}
@keyframes walk{{{frames}}}
@keyframes flip{{0%{{transform:scaleX(1)}}50%,100%{{transform:scaleX(-1)}}}}
@keyframes bob{{to{{transform:translateY(-1.6px)}}}}
@keyframes leg{{from{{transform:rotate(24deg)}}to{{transform:rotate(-24deg)}}}}
@keyframes tail{{from{{transform:rotate(-9deg)}}to{{transform:rotate(14deg)}}}}
@keyframes blink{{0%,94%,100%{{transform:scaleY(1)}}97%{{transform:scaleY(.1)}}}}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}
</style>
<rect width="1200" height="696" rx="28" fill="{CREAM}"/>
{"".join(o)}
<g class="walk" transform="translate({fx:.1f} {fy:.1f})">{CAT}</g>
</svg>
"""


def fetch_views():
    """Total profile views. This endpoint only reads; loading the badge in the README is what counts a visit."""
    req = urllib.request.Request(f"https://hits.sh/api/urns/github.com/{USER}", headers={"User-Agent": "readme-stats"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return int(json.load(r)["total"])


def render_views(n):
    """Same geometry as the pills drawn by buttons() in assets/readme/source/build.py."""
    label = f"{n:,} view" + "s" * (n != 1)
    w = round(84 + width(label, 26) + 28)
    eye = (f'<path d="M29 36C34 28 39 25 44 25S54 28 59 36C54 44 49 47 44 47S34 44 29 36Z" fill="none" stroke="{INK}" stroke-width="4" stroke-linejoin="round"/>'
           f'<circle cx="44" cy="36" r="5.5" fill="{INK}"/>')
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="72" viewBox="0 0 {w} 72" role="img" aria-labelledby="t"><title id="t">{label}</title>'
            f'<rect width="{w}" height="72" rx="36" fill="{CREAM}"/>{eye}{text(label, 78, 45, 26)}</svg>\n')


def test():
    import xml.dom.minidom
    assert longest_streak([1, 1, 0, 3, 1, 2, 0]) == 3 and longest_streak([]) == 0
    empty = {"merged": {"issueCount": 0}, "user": {"repositories": {"nodes": []}, "contributionsCollection": {"contributionCalendar": {
        "totalContributions": 0, "weeks": [{"contributionDays": [{"date": "2026-01-04", "contributionCount": 0}]}] * 2}}}}
    xml.dom.minidom.parseString(render(empty))  # a brand new account still draws
    for n in (0, 1, 279, 1234567):
        xml.dom.minidom.parseString(render_views(n))
    assert "1 view<" in render_views(1) and "1,234,567 views" in render_views(1234567)
    print("ok")


if __name__ == "__main__":
    if "--test" in sys.argv:
        test()
    else:
        (ROOT / "assets/readme/stats.svg").write_text(render(fetch()))
        try:
            (ROOT / "assets/readme/btn-views.svg").write_text(render_views(fetch_views()))
        except (OSError, ValueError, KeyError) as e:
            print(f"::warning::views pill not updated, keeping the last one: {e}")
