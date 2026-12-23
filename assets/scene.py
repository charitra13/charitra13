from builder import LOOP, rect

# ----------------------------------------------------------------- scene pieces
def bubble(T, x, y, w, h, s=4):
    """Solid pixel speech bubble with stepped corners and a tail pointing down-left at the beak."""
    o = [rect(x + 2*s, y, w - 4*s, h, T["bub"]), rect(x + s, y + s, w - 2*s, h - 2*s, T["bub"]), rect(x, y + 2*s, w, h - 4*s, T["bub"])]
    for i in range(4):
        o.append(rect(x + (2 - i)*s, y + h + (i - 1)*s, (6 - i)*s, s, T["bub"]))
    return "".join(o)

def disc(cc, cr, rad):
    """A disc of whole cells for mosaic.tiles, centred on (column, row), radius in px."""
    out = []
    for r in range(int(cr - rad / 9) - 1, int(cr + rad / 9) + 2):
        d = rad ** 2 - ((r + .5 - cr) * 9) ** 2
        if d > 0:
            h = round(d ** .5 / 6)
            out += [(cc - h + i, r, 15) for i in range(2 * h)]
    return out

def ground_shadow(T, cx, y, w):
    """Stepped shadow the island throws on the paper below it."""
    return "".join(rect(cx - k / 2, y + i * 4, k, 4, T["ground"]) for i, k in enumerate(w * f // 16 * 16 for f in (.7, 1, 1, .7)))

def pine(col, base, rows, half):
    """A pixel pine as a mosaic part: four stacked tiers, lit from the right, standing on row `base`."""
    mats, tones, edges = [], [], []
    tier = rows / 4
    for r in range(rows):
        m = t = e = ""
        def reach(hr):     # half width, in half cells, at half row hr
            k = min(3, int(hr / 2 / tier))
            return max(1, round(half * 2 * (.34 + .22 * k) * (hr / 2 - k * tier + .5) / (tier + .3)))
        wt, wb = reach(r * 2), reach(r * 2 + 1)
        for c in range(half * 2):
            q = 0
            for k in (0, 1):
                d = abs(c * 2 + k + .5 - half * 2)
                q |= (d < wt) << k | (d < wb) << (k + 2)
            m += "f" if q else "."
            t += str(min(9, max(0, round(4.5 - (c - half) * 1.1 + (r % tier) * .7)))) if q else "."
            e += f"{q:x}" if q else "."
        mats.append(m); tones.append(t); edges.append(e)
    return col, base - rows, mats, tones, edges

def pct(t):
    return round(t / LOOP * 100, 3)
