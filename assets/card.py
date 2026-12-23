from builder import THEMES, rect
from scene import bubble, disc, ground_shadow, pine
from anim import animation_css, OPENING
from font5x7 import px_text, text_width
from faces import face
from mosaic import mosaic, shadow, on_grid, tiles
import eagle_art as ea

W, H = 900, 340
M = 24                                     # outer margin
PX = 624                                   # stats column
BX, BY, BW, BH = 280, 24, 320, 80          # speech bubble
# The island is one grid of 6 x 9 px cells (see mosaic.py); everything on it is placed by column and row.
CRATES = [(64, 16), (76, 16), (76, 10)]    # the arriving commit first, then the ones behind it
BENCH, BENCH_ROW, BENCH_W = 62, 21, 32
LINE = (CRATES[0][0] - 2, CRATES[0][1] + 2, ["cc"], ["65"], ["ff"])   # the commit's line, reaching for the eagle
DOT = (369, 181)                           # middle of the gap
PINES = [(1, 26, 18, 5), (9, 25, 11, 4), (90, 26, 14, 4)]
L1, L2 = "hi, i'm charitra", "i build & solve"
NAME_AT = len("hi, i'm ")

def bench(T, st, night):
    """Workbench with one inlay per day of the last 14, oldest on the left: ember if there was a contribution."""
    n = BENCH_W
    legs = "..ww" + "." * (n - 8) + "ww.."
    m = ["w" * n, "w" * n] + [legs] * 3
    t = ["1" * n, "6" * n] + [legs.replace("w", "7")] * 3
    o = [mosaic((BENCH, BENCH_ROW, m, t, [r.replace("w", "f") for r in m]), night)]
    x, y = 18 + BENCH * 6 + 13.5, 19 + (BENCH_ROW + 1) * 9
    for i, on in enumerate(st["days14"]):
        o.append(rect(x + i * 12, y, 9, 9, T["accent"] if on else "#33241a"))
    return "".join(o)

def pose(cls, part, wrap="", glyphs=True):
    art = mosaic(part, glyphs=glyphs)
    return f'<g class="{cls}">' + (f'<g class="{wrap}">{art}</g>' if wrap else art) + "</g>"

def eagle(T, st):
    """Poses are whole drawings that swap; the quick ones in between carry no glyphs. Only the last stretch glides."""
    nod = 'transform="translate(-12,9)"'
    wings = [(c, getattr(ea, "WING_" + c[1:])) for c in OPENING]
    bodies = [("bu", ea.BODY_UP), ("bm", ea.BODY_MID), ("bl", ea.BODY_LEAN)]
    shade = "".join(f'<g class="{c}">{shadow(p, "#191a1c")}</g>' for c, p in bodies + wings + [("wr", ea.WING_REACH)])
    shade += f'<g class="hs"><g {nod}>{shadow(ea.HEAD_SLEEP, "#191a1c")}</g></g><g class="hd"><g class="lean">{shadow(ea.HEAD, "#191a1c")}</g></g>'
    o = [f'<g class="hop" opacity="{T["shade"]}">{shade}</g>', mosaic(ea.STUMP, T["night"]), '<g class="hop">']
    o += [pose(c, p, glyphs=c != "bm") for c, p in bodies]
    o.append(pose("wf", ea.WING_FOLDED))
    o += [pose(c, p, glyphs=False) for c, p in wings]
    o.append(pose("wr", ea.WING_REACH, "glide"))
    o.append(f'<g class="hs"><g {nod}>{mosaic(ea.HEAD_SLEEP)}{face("sleep")}</g></g>')
    o.append(f'<g class="hd"><g class="lean">{mosaic(ea.HEAD)}<g class="fopen">{face(st["expr"])}</g><g class="fblink">{face("blink")}</g><g class="ftalk">{face("talk")}</g></g></g>')
    return "".join(o) + "</g>"

def speech(T):
    s, step = 3, 18
    x, y = BX + 18, BY + 14
    o = ['<g class="bub">', bubble(T, BX, BY, BW, BH)]
    for i, ch in enumerate(L1):
        o.append(px_text(ch, x + i * step, y, s, T["bubname"] if i >= NAME_AT else T["bubtext"], cls=f"ch a{i}"))
    for i, ch in enumerate(L2):
        o.append(px_text(ch, x + i * step, y + 30, s, T["bubtext"], cls=f"ch b{i}"))
    # the ember square that ends his name on the portfolio ends the sentence here
    o.append(rect(x + len(L2) * step, y + 30 + 4 * s, 3 * s, 3 * s, T["bubname"], cls=f"ch b{len(L2)}"))
    return "".join(o) + "</g>"

def panel(T, st):
    """Stats: a small label, then the number large and its unit small."""
    days = lambda n: (n, "day" + ("" if n == 1 else "s"))
    cells = [
        (0, 0, "MOOD", (st["mood"], "")),
        (0, 1, "BUILT THIS WEEK", (st["week"], "contribution" + ("" if st["week"] == 1 else "s"))),
        (0, 2, "STREAK", days(st["streak"])),
        (1, 2, "AGE", days(st["age"])),
        (0, 3, "ACTIVE DAYS, 14D", (st["act14"], "of 14")),
    ]
    o = []
    for col, row, label, (big, small) in cells:
        x, y = PX + col * 120, M + row * 56
        o.append(px_text(label, x, y, 2, T["label"]))
        o.append(px_text(str(big), x, y + 19, 3, T["accent"] if label == "MOOD" else T["value"]))
        o.append(px_text(small, x + text_width(str(big), 3) + 9, y + 26, 2, T["value"]))
    y = M + 4 * 56 + 2
    o.append(px_text("POWER", PX, y, 2, T["label"]))
    filled = round(st["act14"] / 14 * 10)
    for i in range(10):
        o.append(rect(W - M - 156 + i * 16, y + 1, 12, 12, T["accent"] if i < filled else T["empty"]))
    o.append(px_text("steady days, it soars", PX, H - M - 14, 2, T["label"]))
    return "".join(o)

def build_svg(theme, st):
    T = THEMES[theme]
    night = T["night"]
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-labelledby="t d">']
    o.append(f"<style>{animation_css(st)}</style>")
    o.append('<title id="t">Pixel eagle for Charitra Jain</title>')
    o.append(f'<desc id="d">A pixel bald eagle on a small floating woodland island. It naps, wakes when a commit crate lands, reaches a wing out to it and says hi. Mood {st["mood"]}, {st["week"]} contributions this week, {st["streak"]} day streak, active on {st["act14"]} of the last 14 days, {st["age"]} days on GitHub.</desc>')
    o.append(f'<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="12" fill="{T["card"]}" stroke="{T["edge"]}" shape-rendering="auto"/>')
    o.append(ground_shadow(T, 316, 318, 432))
    # low sun behind the head, so the white feathers have something to stand against
    o.append(on_grid(f'<path fill="{T["sun"]}" d="{tiles(disc(28, 9, 81))}"/>'))
    o.append(mosaic(ea.ISLAND, night))
    o += [mosaic(pine(*p), night) for p in PINES]
    o.append(bench(T, st, night))
    plus = "".join(rect(18 + x, 19 + y, w, h, "#f3f6fd") for x, y, w, h in ((25.5, 25.5, 3, 15), (19.5, 31.5, 15, 3)))   # an addition
    o.append(f'<defs><g id="crate">{mosaic(ea.CRATE)}{plus}</g></defs>')
    n = st["blocks"]
    at = lambda i: f'<use href="#crate" x="{CRATES[i][0] * 6}" y="{CRATES[i][1] * 9}"/>'
    o += [at(i) for i in range(1, n)]
    if n:
        o.append(f'<g class="drop"><g class="meet">{at(0)}{mosaic(LINE)}</g></g>')
    o.append(eagle(T, st))
    if n:
        o.append(f'<g class="dot">{rect(*DOT, 9, 9, T["accent"])}</g>')
    for i, (x, y, s) in enumerate([(252, 86, 2), (262, 62, 3)]):
        o.append(px_text("z", x, y, s, T["accent"], cls=f"zz z{i}"))
    o.append(speech(T))
    o.append(panel(T, st))
    o.append("</svg>")
    return "".join(o)
