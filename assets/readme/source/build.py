#!/usr/bin/env python3
"""Rebuilds every hand-designed README asset: python3 assets/readme/source/build.py
Illustrations were generated with Codex (imagegen), then traced to vectors; icons are from Simple Icons (CC0);
lettering is outlined from Bricolage Grotesque (OFL). stats.svg is drawn by scripts/stats.py."""
import json, re, sys
from pathlib import Path

SRC = Path(__file__).resolve().parent
OUT = SRC.parent
sys.path.insert(0, str(SRC.parents[2] / "scripts"))
from stats import AMBER, CREAM, INK, RED, SKY, text, width

ICONS = json.loads((SRC / "icons.json").read_text())
STILL = "@media (prefers-reduced-motion:reduce){*{animation:none!important}}"


def image(name, x, y, w, h):
    """Inline a traced illustration. Real paths, no embedded bitmap: GitHub's CSP can block data: URIs."""
    _, _, vw, _, art = re.match(r'<svg[^>]*viewBox="(\S+) (\S+) (\S+) ([^"]+)">(.*)</svg>', (SRC / f"{name}.svg").read_text(), re.S).groups()
    return f'<g transform="translate({x} {y}) scale({w / float(vw):.4f})">{art}</g>'


def icon(name, x, y, size, fill):
    return f'<path fill="{fill}" transform="translate({x} {y}) scale({size / 24})" d="{ICONS[name]}"/>'


def save(name, w, h, title, desc, css, body):
    (OUT / name).write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-labelledby="t d">'
        f'<title id="t">{title}</title><desc id="d">{desc}</desc><style>{css}{STILL if css else ""}</style>\n{body}\n</svg>\n')


# ---------------------------------------------------------------- hero
# An exploded React Native app: four phone-shaped slabs in one axonometric plane, cat on top.
CX, TOP, GAP, A, B = 862, 352, 58, .87, .42
HU, HV, R, THICK = 108, 192, 34, 14   # half width, half height, corner radius, slab thickness


def iso(u, v):
    return A * u - A * v, B * u + B * v


def outline():
    import math
    pts = []
    for cu, cv, a0 in ((HU - R, HV - R, 0), (-HU + R, HV - R, 90), (-HU + R, -HV + R, 180), (HU - R, -HV + R, 270)):
        for k in range(13):
            a = math.radians(a0 + k * 7.5)
            pts.append(iso(cu + R * math.cos(a), cv + R * math.sin(a)))
    return pts


def hull(pts):
    def half(ps):
        h = []
        for p in ps:
            while len(h) > 1 and (h[-1][0] - h[-2][0]) * (p[1] - h[-2][1]) - (h[-1][1] - h[-2][1]) * (p[0] - h[-2][0]) <= 0:
                h.pop()
            h.append(p)
        return h[:-1]
    pts = sorted(set(pts))
    return half(pts) + half(pts[::-1])


def poly(pts):
    return "M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in pts) + "Z"


def slab(i, label, face, side, ink, extra=""):
    top = outline()
    body = hull(top + [(x, y + THICK) for x, y in top])
    # Label sits on the slab, reading along its long front-right edge.
    size = 36
    lab = text(label, 0, 0, size, ink, "display", "middle", 12)
    u0 = HU - 20
    return (f'<g class="s s{i}"><g transform="translate({CX} {TOP + i * GAP})"><path d="{poly(body)}" fill="{side}"/><path d="{poly(top)}" fill="{face}"/>'
            f'{extra}<g transform="matrix({A} {-B} {A} {B} {A * u0:.1f} {B * u0:.1f})">{lab}</g></g></g>')


def plane(inner):
    return f'<g transform="matrix({A} {B} {-A} {B} 0 0)">{inner}</g>'


def hero():
    ui = plane(f'<rect x="{-HU + 22}" y="{-HV + 24}" width="{2 * HU - 44}" height="64" rx="14" fill="{RED}"/>'
               f'<rect x="{-HU + 22}" y="{-HV + 104}" width="96" height="12" rx="6" fill="{INK}"/>')
    slabs = [slab(3, "Kotlin + Swift", INK, "#3A2A24", CREAM), slab(2, "C++ / JSI", AMBER, "#C48F00", INK),
             slab(1, "Fabric", SKY, "#6C9BD1", INK)]
    top = slab(0, "JavaScript", CREAM, "#D3B98F", INK, ui)

    # Signals crossing the bridge-that-isn't: right corner down, left corner up.
    (rx, ry), (lx, ly) = iso(HU - 14, -HV + 14), iso(-HU + 14, HV - 14)
    y0, y1 = TOP + 4, TOP + 3 * GAP
    wires = "".join(f'<path d="M{CX + x:.1f} {y0 + y:.1f}V{y1 + y:.1f}" stroke="{INK}" stroke-width="3" stroke-dasharray="2 8" stroke-linecap="round"/>'
                    f'<circle class="{c}" cx="{CX + x:.1f}" cy="{y0 + y:.1f}" r="8" fill="{CREAM}" stroke="{INK}" stroke-width="3"/>'
                    for x, y, c in ((rx, ry, "down"), (lx, ly, "up")))

    # Tail: short round-capped segments, each rotating inside the previous one, so it curls.
    seg = ""
    n = 11
    for i in reversed(range(n)):
        w = 27 - i * .9
        seg = (f'<g transform="translate({0 if i == 0 else 19} 0)"><g class="t" style="animation-delay:{-3 + i * .17:.2f}s">'
               f'<path d="M0 0H19" stroke-width="{w:.1f}"/>{seg}</g></g>')
    cw = 232
    ch = cw * 1097 / 894
    cx, cy = CX - cw / 2 - 2, TOP + 24 - ch
    k = cw / 894   # eye positions were measured on the 894px master
    tail = f'<g fill="none" stroke="{INK}" stroke-linecap="round" transform="translate({cx + 62:.1f} {cy + ch - 34:.1f}) rotate(158)">{seg}</g>'

    eyes = ""
    for ex, ey in ((325, 326), (568.5, 328)):
        x, y = cx + ex * k, cy + ey * k
        eyes += (f'<g transform="translate({x:.1f} {y:.1f})"><g class="look"><ellipse class="pupil" rx="5.5" ry="15" fill="{INK}"/>'
                 f'<circle cx="4" cy="-7" r="3" fill="{CREAM}"/></g><ellipse class="lid" rx="24" ry="24" fill="{INK}"/></g>')

    def hop(s, x, y, size, delay):
        out = ""
        for i, c in enumerate(s):
            out += f'<g class="hop" style="animation-delay:{delay - i * .07:.2f}s">{text(c, x, y, size, CREAM, "display")}</g>'
            x += width(c, size, "display")
        return out
    # The cat glances left at 46% of its loop; the name flinches as the look lands, nearest letter first.
    name = hop("Divyanshu", 56, 214, 160, .62) + hop("Patil", 56, 358, 160, .34)

    css = f"""
.s,.cat{{animation:float 5s ease-in-out infinite alternate}}.s1{{animation-delay:-.7s}}.s2{{animation-delay:-1.4s}}.s3{{animation-delay:-2.1s}}
.t{{animation:curl 3s ease-in-out infinite alternate}}
.look{{animation:look 9s cubic-bezier(.7,0,.2,1) infinite}}.pupil{{animation:dilate 9s ease-in-out infinite}}
.lid{{transform:scaleY(0);transform-origin:0 -24px;animation:blink 9s linear infinite}}
.hop{{animation:hop 9s cubic-bezier(.3,0,.2,1) infinite}}
.down{{animation:down 2.6s cubic-bezier(.6,0,.3,1) infinite}}.up{{animation:up 2.6s cubic-bezier(.6,0,.3,1) -1.3s infinite}}
@keyframes float{{from{{transform:translateY(-5px)}}to{{transform:translateY(5px)}}}}
@keyframes curl{{from{{transform:rotate(-13deg)}}to{{transform:rotate(1deg)}}}}
@keyframes look{{0%,44%{{transform:translate(0,0)}}47%,66%{{transform:translate(-7px,1px)}}69%,100%{{transform:translate(0,0)}}}}
@keyframes dilate{{0%,20%{{transform:scaleX(1)}}26%,42%{{transform:scaleX(2)}}48%,64%{{transform:scaleX(.8)}}72%,88%{{transform:scaleX(2.2)}}96%,100%{{transform:scaleX(1)}}}}
@keyframes blink{{0%,15%,18%,67%,70%,71.5%,74.5%,100%{{transform:scaleY(0)}}16.5%,68.5%,73%{{transform:scaleY(1)}}}}
@keyframes hop{{0%,47%,56%,100%{{transform:translateY(0)}}50%{{transform:translateY(-16px)}}53%{{transform:translateY(3px)}}}}
@keyframes down{{from{{transform:translateY(0)}}to{{transform:translateY({3 * GAP}px)}}}}
@keyframes up{{from{{transform:translateY({3 * GAP}px)}}to{{transform:translateY(0)}}}}
"""
    save("hero.svg", 1200, 676, "Divyanshu Patil: React Native, all the way down",
         "A black cat sits on an exploded React Native app made of four layers, JavaScript, Fabric, C++ with JSI, and Kotlin with Swift, and stares at the viewer.", css,
         f'<clipPath id="r"><rect width="1200" height="676" rx="28"/></clipPath><g clip-path="url(#r)"><rect width="1200" height="676" fill="{RED}"/>'
         f'<circle cx="{CX}" cy="244" r="226" fill="{AMBER}"/>{name}'
         f'{text("React Native,", 60, 470, 50, INK, "display")}{text("all the way down.", 60, 526, 50, INK, "display")}'
         f'{text("cats n’ code, Pune", 60, 612, 25, INK)}'
         f'{"".join(slabs)}{wires}{top}<g class="cat">{image("cat", round(cx, 1), round(cy, 1), cw, round(ch, 1))}{eyes}{tail}</g></g>')


# ---------------------------------------------------------------- games banner
def games():
    h, bx, by = 400, 723, 169   # bx, by: top of the spring in the illustration
    ball = (f'<g class="y"><g class="q"><circle cx="{bx}" cy="{by - 33}" r="30" fill="{SKY}" stroke="{CREAM}" stroke-width="6"/>'
            f'<ellipse cx="{bx + 3}" cy="{by - 42}" rx="3" ry="4.5" fill="{INK}"/><ellipse cx="{bx + 16}" cy="{by - 43}" rx="3" ry="4.5" fill="{INK}"/></g></g>')
    save("games.svg", 1200, h, "Lately, I'm building games", "A hand-drawn pile of platform blocks, a gamepad, a coin and a flag, with a small round hero bouncing on a spring.",
         f""".y{{animation:y .72s cubic-bezier(.2,.7,.4,1) infinite alternate}}.q{{transform-origin:{bx}px {by}px;animation:q 1.44s linear infinite}}
@keyframes y{{from{{transform:translateY(0)}}to{{transform:translateY(-92px)}}}}
@keyframes q{{0%,100%{{transform:scale(1.2,.76)}}10%,90%{{transform:scale(.92,1.1)}}30%,70%{{transform:scale(1,1)}}}}""",
         f'<clipPath id="r"><rect width="1200" height="{h}" rx="28"/></clipPath><g clip-path="url(#r)">{image("games", 0, 0, 1200, h)}{ball}'
         f'{text("Lately, I’m", 56, 186, 92, CREAM, "display")}{text("building games.", 56, 274, 92, AMBER, "display")}</g>')


# ---------------------------------------------------------------- stack
def stack():
    rows = [("App", CREAM, INK, [("react", "React Native"), ("expo", "Expo"), ("typescript", "TypeScript"), ("nextdotjs", "Next.js")]),
            ("Native", SKY, INK, [("cplusplus", "C++"), ("kotlin", "Kotlin"), ("swift", "Swift"), (None, "Objective-C++")]),
            ("Server", AMBER, INK, [("nodedotjs", "Node.js"), ("fastapi", "FastAPI"), ("postgresql", "Postgres"), ("supabase", "Supabase")]),
            ("Also", INK, CREAM, [("godotengine", "Godot"), (None, "Phaser 4"), ("revenuecat", "RevenueCat"), ("docker", "Docker")])]
    body, rh = "", 112
    for i, (label, bg, fg, items) in enumerate(rows):
        y = i * rh
        body += f'<rect y="{y}" width="1200" height="{rh + 1}" fill="{bg}"/>' + text(label, 56, y + 76, 58, fg, "display")
        for j, (ic, name) in enumerate(items):
            x = 280 + j * 226
            body += (icon(ic, x, y + 40, 32, fg) if ic else f'<circle cx="{x + 16}" cy="{y + 56}" r="13" fill="none" stroke="{fg}" stroke-width="5"/>')
            body += text(name, x + 44, y + 64, 25, fg)
    h = rh * 4
    save("stack.svg", 1200, h, "Tech stack", "; ".join(f"{r[0]}: " + ", ".join(n for _, n in r[3]) for r in rows), "",
         f'<clipPath id="r"><rect width="1200" height="{h}" rx="28"/></clipPath><g clip-path="url(#r)">{body}</g>')


# ---------------------------------------------------------------- covers, buttons
def covers():
    for name, title, sub, fill in (("blooby", "Blooby", "Mascot animation studio", INK), ("typerich", "TypeRich", "TextInput that takes images", INK),
                                   ("sailors", "Sailors", "Public speaking coach", CREAM), ("spoiler", "Spoiler Text", "Tap to reveal", INK)):
        save(f"cover-{name}.svg", 1200, 800, title, sub, "",
             f'<clipPath id="r"><rect width="1200" height="800" rx="40"/></clipPath><g clip-path="url(#r)">{image(name, 0, 0, 1200, 800)}'
             f'{text(title, 60, 164, 136, fill, "display")}{text(sub, 64, 226, 42, fill)}</g>')


def buttons():
    for name, label, bg in (("x", "okkdiv", AMBER), ("linkedin", "divyanshupatil", SKY), ("email", "Email me", RED)):
        w = round(84 + width(label, 26) + 28)
        mark = (f'<rect x="26" y="18" width="36" height="36" rx="8" fill="{INK}"/>' + text("in", 44, 46, 28, bg, "display", "middle") if name == "linkedin"
                else icon("gmail" if name == "email" else "x", 28, 20, 32, INK))
        save(f"btn-{name}.svg", w, 72, label, f"{name} link", "", f'<rect width="{w}" height="72" rx="36" fill="{bg}"/>{mark}{text(label, 78, 45, 26, INK)}')



for f in (hero, games, stack, covers, buttons):
    f()
