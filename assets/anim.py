from builder import LOOP
from scene import pct

# The 14 s story, in seconds
T_DROP0, T_LAND = 1.6, 2.6      # commit crate falls and lands
T_WAKE = 3.1                    # eagle wakes with a hop
T_OPEN = 4.1                    # wing starts to open
OPENING = ["w1", "w2", "w3", "w4", "w5"]   # in-between wing poses, folded to open
FRAME = .08                     # each one is held this long
T_REACH, T_MEET = 4.5, 5.6      # wing and crate glide toward each other and stop just short
T_BUB = 5.9                     # bubble pops in
T_TYPE0 = 6.2                   # typing starts
T_WAVE = 11.0                   # second hop, the wing dips and reaches again
T_END = 13.0                    # bubble leaves, wing folds
T_SLEEP = 13.4
CHAR_DT = 0.1
BLINKS = [5.2, 8.9, 12.3]
OUT = "animation-timing-function:cubic-bezier(.2,.7,.2,1)"

def animation_css(st):
    active = st["blocks"] > 0
    c = ["svg{shape-rendering:crispEdges}"]
    # default pose: also what reduced motion shows
    asleep, awake = ".bu,.wf,.hs,.zz", ".bl,.wr,.hd,.dot"
    c.append(f"{asleep},.bm,.{',.'.join(OPENING)},.ftalk,.fblink{{opacity:0}}")
    if not active:
        # no commits this week: it stays asleep, the bubble still greets
        c.append(f"{asleep}{{opacity:1}}{awake}{{opacity:0}}")
    c.append("@media (prefers-reduced-motion:reduce){*{animation:none!important}}")

    def key(name, points, extra="", ease="linear"):
        """points: (seconds, css). Runs once per loop."""
        c.append(f"@keyframes {name}{{" + "".join(f"{pct(t)}%{{{p}}}" for t, p in points) + "}")
        c.append(f".{name}{{animation:{name} {LOOP:g}s {ease} infinite{extra}}}")

    def show(name, *spans):
        """Visible only during the given (start, end) spans, switched without a fade."""
        pts = [(0, "opacity:%d" % (spans[0][0] == 0))]
        for a, b in spans:
            pts += [(a, "opacity:1")] * (a > 0) + [(b, "opacity:0")] * (b < LOOP)
        key(name, pts, ease="step-end")

    c.append("@keyframes zz{0%{opacity:0;transform:translateY(6px)}30%,60%{opacity:1}100%{opacity:0;transform:translateY(-8px)}}")
    if not active:
        c.append(".zz{animation:zz 3.5s ease-in-out infinite}.z1{animation-delay:-2.8s}")
        return "".join(c)

    # poses: the wing unfolds, dips on the second hop, and folds away again
    dip = T_WAVE + 3 * FRAME
    for i, w in enumerate(OPENING):
        k = len(OPENING) - 1 - i                  # steps away from fully open
        spans = [(T_OPEN + i * FRAME, T_OPEN + (i + 1) * FRAME), (T_END + k * FRAME, T_END + (k + 1) * FRAME)]
        if k == 0:
            spans[1:1] = [(T_WAVE, T_WAVE + FRAME), (dip, dip + FRAME)]
        if k == 1:
            spans[1:1] = [(T_WAVE + FRAME, dip)]
        show(w, *spans)
    lean, back_up = T_OPEN + 3 * FRAME, T_END + 2 * FRAME
    show("bu", (0, T_OPEN + FRAME), (back_up + 2 * FRAME, LOOP))
    show("bm", (T_OPEN + FRAME, lean), (back_up, back_up + 2 * FRAME))
    show("bl", (lean, back_up))
    show("wf", (0, T_OPEN), (T_SLEEP, LOOP))
    show("wr", (T_REACH, T_WAVE), (dip + FRAME, T_END))
    show("hs", (0, T_WAKE), (T_SLEEP, LOOP))
    show("hd", (T_WAKE, T_SLEEP))
    back, home = "transform:translate(-12px,0)", "transform:none"
    key("lean", [(0, back), (T_OPEN, f"{back};{OUT}"), (T_OPEN + .5, home), (T_END, home), (T_END + .35, back), (LOOP, back)])
    near = "transform:translateX(-7px)"
    key("glide", [(0, near), (T_REACH, f"{near};{OUT}"), (T_MEET, home), (dip, home), (dip + FRAME, f"{near};{OUT}"), (dip + .7, home), (LOOP, home)])
    key("meet", [(0, "transform:translateX(12px)"), (T_REACH, f"transform:translateX(12px);{OUT}"), (T_MEET, home), (LOOP, home)])
    key("dot", [(0, "opacity:0;transform:scale(0)"), (T_MEET - .25, f"opacity:0;transform:scale(0);{OUT}"), (T_MEET + .1, "opacity:1;transform:none"),
                (T_END, "opacity:1;transform:none"), (T_END + .15, "opacity:0;transform:scale(0)"), (LOOP, "opacity:0;transform:scale(0)")],
        ";transform-origin:373.5px 185.5px")
    # crate falls, settles once, leaves when the eagle is asleep again
    fall = "transform:translateY(-240px)"
    key("drop", [(0, "opacity:0;" + fall), (T_DROP0, f"opacity:1;{fall};animation-timing-function:cubic-bezier(.5,0,.9,.6)"), (T_LAND, home),
                 (T_LAND + .1, "transform:translateY(-5px)"), (T_LAND + .22, home), (T_SLEEP + .1, "opacity:1;transform:none"), (T_SLEEP + .5, "opacity:0;transform:none"), (LOOP, "opacity:0")])
    # hops: a big one on waking, a small one before the end
    j = lambda y: f"transform:translateY(-{y}px)"
    key("hop", [(0, home), (T_WAKE, f"{home};{OUT}"), (T_WAKE + .16, j(14) + ";animation-timing-function:ease-in"), (T_WAKE + .34, home),
                (T_WAVE, f"{home};{OUT}"), (T_WAVE + .18, j(9) + ";animation-timing-function:ease-in"), (T_WAVE + .36, home), (LOOP, home)])
    # faces
    show("fblink", *[(t, t + .16) for t in BLINKS])
    marks = [0] + [x for t in BLINKS for x in (t, t + .16)] + [LOOP]
    show("fopen", *zip(marks[::2], marks[1::2]))
    # the beak opens on every third letter, so it moves with the words
    show("ftalk", *[(T_TYPE0 + i * CHAR_DT, T_TYPE0 + i * CHAR_DT + .16) for i in range(0, 34, 3)])
    # zzz, only in the sleeping part of the loop
    for i in range(2):
        a = .15 + i * .5
        key(f"z{i}", [(0, "opacity:0;transform:translateY(5px)"), (a, "opacity:0;transform:translateY(5px)"), (a + .5, "opacity:1;transform:none"),
                      (2.6, "opacity:1;transform:translateY(-6px)"), (T_WAKE, "opacity:0;transform:translateY(-9px)"), (LOOP, "opacity:0")])
    # speech bubble and typing
    key("bub", [(0, "opacity:0;transform:scale(.9)"), (T_BUB, f"opacity:0;transform:scale(.9);{OUT}"), (T_BUB + .25, "opacity:1;transform:none"),
                (T_END, "opacity:1;transform:none"), (T_END + .2, "opacity:0;transform:scale(.95)"), (LOOP, "opacity:0;transform:scale(.95)")],
        ";transform-origin:276px 110px")
    n1, n2 = len("hi, i'm charitra"), len("i build & solve") + 1   # the full stop counts
    # each letter runs the same loop, shifted to start when it is typed; it hides again once the bubble has gone
    c.append(f".ch{{animation:ch {LOOP:g}s step-end infinite}}@keyframes ch{{0%{{opacity:1}}{pct(8)}%,100%{{opacity:0}}}}")
    for cls, n, t0 in (("a", n1, T_TYPE0), ("b", n2, T_TYPE0 + (n1 + 2) * CHAR_DT)):
        for i in range(n):
            c.append(f".{cls}{i}{{animation-delay:{t0 + i * CHAR_DT - LOOP:.2f}s}}")
    return "".join(c)
