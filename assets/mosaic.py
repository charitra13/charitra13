"""Glyph-tile engine. Art is rows of text; every cell becomes a tinted tile with one tiny glyph on it.

A part is (col, row, mats, tones, edges). mats picks the material, tones runs 0 (lit) to 9 (deep shadow),
edges is a hex mask of the four quarters of the cell, so silhouettes are cut finer than the cells.
"""
CW, CH = 4, 6          # one cell in art units; a glyph is 3 x 5
U = 1.5                # px per art unit, so a cell is 6 x 9 px on the card
GX, GY = 18, 19        # top left corner of the grid on the card
NIGHT = "#16243a"

# material -> (glyph choices per tone, tile stops, ink stops), lit to shadow
MATERIALS = {
    # the living side: warm, spelled with the letters of "charitra"
    "b": (". :. ir rt tc chi hac aRh RAH AHR".split(),
          ["#f8d9ba", "#edb588", "#cf8450", "#96512b", "#5f2d18"], ["#c9713a", "#a9501f", "#7c3111", "#451a0a", "#260d05"]),
    "h": ("_ _ . . : i ir rt tc cha".split(),
          ["#ffffff", "#f6f8fc", "#e1e7f3", "#b7c2dd", "#7f8cb4"], ["#dde4f2", "#c3cde6", "#93a2cc", "#5d6da2", "#3a4778"]),
    "g": ("_ . : - = + =+ +# # #".split(),
          ["#fff0b0", "#ffd75e", "#f8b32c", "#dc8a1a", "#9a550f"], ["#e8ae38", "#cf8a0d", "#9a5906", "#663603", "#351a02"]),
    "w": ("_ . : | |/ / |I IH H H".split(),
          ["#e6c9a2", "#cba070", "#a37449", "#73492b", "#49301f"], ["#b58656", "#8d5d33", "#613b1e", "#3b2212", "#20120a"]),
    "t": ("v v v v v v v v v v".split(), ["#7a6d6a", "#4b4140", "#2d2526"], ["#b9aeb0", "#6d6264", "#0d090a"]),
    # the machine side: cool, zeros and ones only
    "c": ("_ . : i 1 1 10 01 0 0".split(),
          ["#e6ecf9", "#bccaed", "#8fa5dc", "#5f78bd", "#394c86"], ["#c3d0ef", "#8ea4de", "#5b75c0", "#334a90", "#1b2a5c"]),
    # the island: grass, pines, rock
    "s": ("_ . , . , ; ; v w w".split(),
          ["#c9e08c", "#afd16e", "#8bba57", "#649a46", "#467838"], ["#aecb70", "#8fba52", "#6b9d3f", "#497a34", "#2e5829"]),
    "f": (". : ^ ^ v v Y Y A A".split(),
          ["#8cc06c", "#62a459", "#40854a", "#2d663d", "#204b31"], ["#6da856", "#478847", "#2c693a", "#1c4c2d", "#123221"]),
    "r": ("_ . : / L / N N H H".split(),
          ["#dcb596", "#c2957a", "#a1745e", "#7c5649", "#573b36"], ["#c0957a", "#a1745e", "#7f5748", "#5b3d35", "#3a2624"]),
}
# a few inverted cells, like loose bits of colour in the weave
ACCENTS = {"1": ("#2f5fd0", "#dfe8ff", "1"), "3": ("#2f9a72", "#e2fff2", "h"), "4": ("#f2b632", "#5a3204", "a")}

GLYPHS = {
    "_": "... ... ... ... ...", ".": "... ... ... ... .#.", ":": "... .#. ... .#. ...",
    "i": ".#. ... .#. .#. .#.", "r": "... ... ##. #.. #..", "t": ".#. ### .#. .#. .##",
    "c": "... .## #.. #.. .##", "h": "#.. #.. ##. #.# #.#", "a": "... ##. .## #.# ###",
    "R": "##. #.# ##. #.# #.#", "A": ".#. #.# ### #.# #.#", "1": ".#. ##. .#. .#. ###",
    "0": "### #.# #.# #.# ###", "-": "... ... ### ... ...", "=": "... ### ... ### ...",
    "+": "... .#. ### .#. ...", "#": "#.# ### #.# ### #.#", "|": ".#. .#. .#. .#. .#.",
    "/": "..# ..# .#. #.. #..", "I": "### .#. .#. .#. ###", "H": "#.# #.# ### #.# #.#",
    "^": "... .#. #.# ... ...", "v": "... #.# #.# .#. ...", ",": "... ... ... .#. #..", ";": "... .#. ... .#. #..",
    "w": "... #.# #.# ### #.#", "Y": "#.# #.# .#. .#. .#.", "L": "#.. #.. #.. #.. ###", "N": "##. #.# #.# #.# #.#",
}


def lerp(stops, t):
    """Colour at t (0..1) along evenly spaced hex stops."""
    p = t * (len(stops) - 1)
    i = min(int(p), len(stops) - 2)
    a, b = ([int(s[k:k + 2], 16) for k in (1, 3, 5)] for s in stops[i:i + 2])
    return "#" + "".join(f"{round(x + (y - x) * (p - i)):02x}" for x, y in zip(a, b))


def glyph_path(ch, x, y):
    """Stroke path for a glyph, one horizontal dash per pixel run, each placed relative to the last."""
    out, px, py = [], 0, 0
    for r, row in enumerate(GLYPHS[ch].split()):
        c = 0
        while c < 3:
            n = len(row[c:]) - len(row[c:].lstrip("#"))
            if n:
                out.append(f"m{x + c - px} {y + r - py}h{n}" if out else f"M{x + c} {y + r}.5h{n}")
                px, py = x + c + n, y + r
            c += n or 1
    return "".join(out)


def tiles(cells):
    """Path for (col, row, quarter mask) cells. Quarters: 1 top left, 2 top right, 4 bottom left, 8 bottom right."""
    runs = {}
    for c, r, q in cells:
        for half, bits in ((0, q & 3), (1, q >> 2)):
            for k in (0, 1):
                if bits >> k & 1:
                    runs.setdefault(r * 2 + half, []).append(c * 2 + k)
    spans = {}
    for y, xs in runs.items():
        start = prev = None
        for x in sorted(xs) + [None]:
            if prev is not None and x != prev + 1:
                spans.setdefault((start, prev + 1), []).append(y)
                start = x
            elif prev is None:
                start = x
            prev = x
    out = []
    for (x0, x1), ys in spans.items():
        ys = sorted(ys)
        while ys:
            n = 1
            while n < len(ys) and ys[n] == ys[0] + n:
                n += 1
            w = (x1 - x0) * 2
            out.append(f"M{x0 * 2} {ys[0] * 3}h{w}v{n * 3}h-{w}z")
            ys = ys[n:]
    return "".join(out)


def cells_of(part):
    c0, r0, mats, tones, edges = part
    for r, (ms, ts, es) in enumerate(zip(mats, tones, edges)):
        for c, (m, t, e) in enumerate(zip(ms, ts, es)):
            if m != ".":
                yield c + c0, r + r0, m, int(t), int(e, 16)


def on_grid(inner):
    """Place art units on the stage grid."""
    return f'<g transform="translate({GX},{GY}) scale({U})">{inner}</g>'


def mosaic(part, night=0, glyphs=True):
    """Draw a baked part. night (0..1) dims it. Poses that only flash past skip their glyphs to keep the file small."""
    groups, fills, inks = {}, [], []
    for c, r, m, t, e in cells_of(part):
        groups.setdefault((m, 0 if m in ACCENTS else t), []).append((c, r, e))
    for (m, t), cells in sorted(groups.items()):
        if m in ACCENTS:
            tile, ink, ramp = ACCENTS[m]
        else:
            ramp, tile, ink = MATERIALS[m]
            ramp, tile, ink = ramp[t], lerp([lerp(tile, t / 9), NIGHT], night), lerp([lerp(ink, t / 9), NIGHT], night)
        fills.append(f'<path fill="{tile}" d="{tiles(cells)}"/>')
        d = "".join(glyph_path(ramp[(c * 7 + r * 5 + c * r) % len(ramp)], c * CW, r * CH) for c, r, q in cells if q == 15 and glyphs)
        if d:
            inks.append(f'<path stroke="{ink}" d="{d}"/>')
    return on_grid("".join(fills) + '<g fill="none" shape-rendering="geometricPrecision">' + "".join(inks) + "</g>")


def shadow(part, fill, dx=-1, dy=1):
    """Blocky cast shadow: the silhouette moved by whole cells."""
    return on_grid(f'<path fill="{fill}" d="{tiles([(c + dx, r + dy, e) for c, r, m, t, e in cells_of(part)])}"/>')
