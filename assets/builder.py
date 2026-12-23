#!/usr/bin/env python3
"""Pixel builder-bot header for github.com/charitra13 (draft).

Reads Charitra's public contribution graph and draws an original animated
pixel-art builder robot as bot-light.svg and bot-dark.svg. The robot idles at
its workbench with its eyes dim, a commit block drops onto the bench, it wakes
up, solders the block onto a little tower with sparks, then a pixel speech
bubble types "hi, i'm charitra" / "i build & solve things". It blinks while
you read, gives a little hop, and goes back to standby. Standard library only.
"""
import datetime as dt, json, os, re, sys, urllib.request
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from font5x7 import px_text, text_width

USER = "charitra13"
JOINED = dt.date(2024, 6, 26)
HERE = os.path.dirname(os.path.abspath(__file__))
LOOP = 14.0  # seconds

# ----------------------------------------------------------------- data
def from_api(token):
    q = ("query($login:String!){user(login:$login){contributionsCollection{contributionCalendar"
         "{weeks{contributionDays{date contributionCount}}}}}}")
    req = urllib.request.Request("https://api.github.com/graphql",
        data=json.dumps({"query": q, "variables": {"login": USER}}).encode(),
        headers={"Authorization": f"bearer {token}", "User-Agent": "builder-bot/1.0"})
    weeks = json.load(urllib.request.urlopen(req, timeout=30))["data"]["user"]["contributionsCollection"]["contributionCalendar"]["weeks"]
    return {d["date"]: d["contributionCount"] for w in weeks for d in w["contributionDays"]}

def from_page():
    req = urllib.request.Request(f"https://github.com/users/{USER}/contributions", headers={"User-Agent": "builder-bot/1.0"})
    html = urllib.request.urlopen(req, timeout=30).read().decode()
    ids = {i: d for d, i in re.findall(r'data-date="(\d{4}-\d\d-\d\d)" id="(contribution-day-component-[\d-]+)"', html)}
    days = {}
    for i, t in re.findall(r'<tool-tip[^>]*for="(contribution-day-component-[\d-]+)"[^>]*>([^<]*)</tool-tip>', html):
        if i in ids:
            m = re.match(r"\s*(\d[\d,]*)", t)
            days[ids[i]] = int(m.group(1).replace(",", "")) if m else 0
    return days

def stats(days, today):
    last = max(dt.date.fromisoformat(d) for d in days)
    today = min(today, last)
    week_start = today - dt.timedelta((today.weekday() + 1) % 7)   # GitHub weeks start on Sunday
    week = sum(v for d, v in days.items() if week_start <= dt.date.fromisoformat(d) <= today)
    last7 = sum(days.get((today - dt.timedelta(i)).isoformat(), 0) for i in range(7))
    d, streak = today, 0
    if days.get(d.isoformat(), 0) == 0:
        d -= dt.timedelta(1)          # today may still be in progress
    while days.get(d.isoformat(), 0) > 0:
        streak += 1
        d -= dt.timedelta(1)
    longest = run = 0
    for k in sorted(days):
        run = run + 1 if days[k] > 0 else 0
        longest = max(longest, run)
    year = sum(days.values())
    age = (today - JOINED).days
    # Consistency, not volume: current streak plus how many of the last 14 days had contributions.
    act7 = sum(1 for i in range(7) if days.get((today - dt.timedelta(i)).isoformat(), 0) > 0)
    days14 = [int(days.get((today - dt.timedelta(i)).isoformat(), 0) > 0) for i in range(13, -1, -1)]   # oldest first
    act14 = sum(days14)
    if act14 == 0:
        mood, expr = "low", "sleepy"
    elif streak >= 10 and act14 >= 11:
        mood, expr = "thriving", "happy"
    elif streak >= 5 and act14 >= 9:
        mood, expr = "happy", "happy"
    elif streak >= 3 or act14 >= 7:
        mood, expr = "okay", "open"
    elif streak >= 1 or act14 >= 3:
        mood, expr = "sleepy", "sleepy"
    else:
        mood, expr = "low", "sleepy"
    blocks = 0 if week == 0 else 1 if week < 10 else 2 if week < 30 else 3
    charge = 0 if week == 0 else min(10, max(1, -(-week // 8)))
    return dict(week=week, last7=last7, streak=streak, longest=longest, year=year, age=age,
                mood=mood, expr=expr, act7=act7, act14=act14, days14=days14, blocks=blocks, charge=charge, today=today.isoformat(), week_start=week_start.isoformat())

# ----------------------------------------------------------------- themes
THEMES = {
  # paper and ink with one ember accent, as on charitrajain.com
  "light": dict(card="#fcfcfa", edge="#e6e5e0", label="#6a6a66", value="#191a1c", accent="#f26028", empty="#e2e1dc",
                sun="#ffd3bb", ground="#efeeea", shade=.13, night=0, bub="#191a1c", bubtext="#fcfcfa", bubname="#ff814a"),
  "dark": dict(card="#151719", edge="#2a2d31", label="#9a9da1", value="#fcfcfa", accent="#ff814a", empty="#2f3236",
               sun="#a8431c", ground="#0c0d0f", shade=.4, night=.22, bub="#fcfcfa", bubtext="#191a1c", bubname="#d9480f"),
}

# ----------------------------------------------------------------- pixel helpers
def sprite(rows, colors, x=0, y=0, s=1, cls=""):
    """rows: list of strings; colors: char -> fill. Merges horizontal runs."""
    out = []
    for r, row in enumerate(rows):
        c = 0
        while c < len(row):
            ch = row[c]
            if ch in colors:
                c2 = c
                while c2 < len(row) and row[c2] == ch:
                    c2 += 1
                out.append(f'<rect x="{x + c*s:g}" y="{r*s + y:g}" width="{(c2-c)*s:g}" height="{s:g}" fill="{colors[ch]}"/>')
                c = c2
            else:
                c += 1
    a = f' class="{cls}"' if cls else ""
    return f'<g{a} shape-rendering="crispEdges">' + "".join(out) + "</g>"

def rect(x, y, w, h, fill, cls=""):
    a = f' class="{cls}"' if cls else ""
    return f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" fill="{fill}"{a}/>'

# ----------------------------------------------------------------- the robot
# 24 wide x 27 tall. O outline, B body, H highlight, S shade, V screen, E eye,
# e dim eye, C cheek, M mouth, A antenna lamp, T antenna stem/metal
HEAD = [
"..........AAAA..........",
"..........AAAA..........",
"...........TT...........",
"...........TT...........",
"......OOOOOOOOOOOO......",
".....OBBBBBBBBBBBBO.....",
"....OBHHBBBBBBBBBBBO....",
"...OOBBBBBBBBBBBBBBOO...",
"..OTOBVVVVVVVVVVVVBOTO..",
"..OTOBVVVVVVVVVVVVBOTO..",
"..OOOBVVVVVVVVVVVVB000..",
"...OOBVVVVVVVVVVVVBBO...",
"...OOBBBBBBBBBBBBBBBO...",
"....OBBBBBBBBBBBBBBO....",
".....OBBBBBBBBBBBBO.....",
"......OOOOOOOOOOOO......",
]
HEAD = [r.replace("0", "O") for r in HEAD]
EYES_OPEN = [
"........EE....EE........",
"........EE....EE........",
".......CEE....EEC.......",
".........M..M...........",
"..........MM............",
]
EYES_TALK = [
"........EE....EE........",
"........EE....EE........",
".......CEE....EEC.......",
"..........MM............",
".........MMMM...........",
]
EYES_BLINK = [
"........................",
"........................",
".......CEE....EEC.......",
".........M..M...........",
"..........MM............",
]
EYES_SLEEP = [
"........................",
"........................",
".......Cee....eeC.......",
"..........MM............",
"........................",
]
TORSO = [
".......OOOOOOOOOO.......",
"......OBBBBBBBBBBO......",
"......OBVVVVVVVVBO......",
"......OBVVVVVVVVBO......",
"......OBVVVVVVVVBO......",
"......OBBBBBBBBBBO......",
".......OBSSSSSSBO.......",
".......OOOOOOOOOO.......",
]
LEGS = [
"........OOO..OOO........",
"........OBO..OBO........",
".......OOSSOOSSOO.......",
".......OOOOOOOOOO.......",
]
ARM_L_DOWN = ["........................", ".OOO....................", ".OBBO...................", ".OBBO...................", ".OBSO...................", "..OO...................."]
ARM_L_UP   = ["OOO.....................", "OBBO....................", "OBBO....................", ".OBO....................", ".OBO....................", ".OSO....................", "..OO...................."]
ARM_R_DOWN = ["........................", "....................OOO.", "...................OBBO.", "...................OBBO.", "...................OSBO.", "....................OO.."]
ARM_R_WORK = ['....................................................................................', '....................................................................................', '....................................................................................', '....................................................................................', '....................................................................................', '....................................................................................', '....................................................................................', '....................................................................................', '....................................................................................', '....................................................................................', '....................................................................................', '....................................................................................', '....................................................................................', '............................OOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOO...', '..........................OOBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBWWWTTTTTO..', '........................OOBBSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSWWWTTTTTO..', '......................OOBBSSOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOO...', '....................OOBBSSOO........................................................', '....................OBSSOO..........................................................', '....................OSOO............................................................', '....................OO..............................................................', '....................................................................................', '....................................................................................', '....................................................................................', '....................................................................................', '....................................................................................', '....................................................................................']

def robot(T, S=5):
    """Robot drawn in local coords, S px per art pixel. Returns dict of parts."""
    col = {"O": T["out"], "B": T["body"], "H": T["bodyhi"], "S": T["shade"], "V": T["screen"],
           "E": T["eye"], "e": T["eyeoff"], "C": T["cheek"], "M": T["eye"], "A": T["accent"], "T": T["metal"]}
    colsleep = dict(col, A=T["shade"], M=T["eyeoff"])
    p = {}
    p["head"] = sprite(HEAD, col, s=S)
    p["headsleep"] = sprite(HEAD, colsleep, s=S)
    ey = 8 * S
    p["open"] = sprite(EYES_OPEN, col, y=ey, s=S)
    p["talk"] = sprite(EYES_TALK, col, y=ey, s=S)
    p["blink"] = sprite(EYES_BLINK, col, y=ey, s=S)
    p["sleep"] = sprite(EYES_SLEEP, colsleep, y=ey, s=S)
    p["torso"] = sprite(TORSO, col, y=16 * S, s=S)
    # chest light
    p["chest"] = rect(11 * S, 18 * S, 2 * S, S, T["accent"]) + rect(11 * S, 19 * S, 2 * S, S, T["cheek"])
    p["legs"] = sprite(LEGS, col, y=24 * S, s=S)
    p["armL"] = sprite(ARM_L_DOWN, col, y=17 * S, s=S)
    p["armLup"] = sprite(ARM_L_UP, col, y=15 * S, s=S)
    p["armR"] = sprite(ARM_R_DOWN, col, y=17 * S, s=S)
    work = {"O": T["out"], "B": T["body"], "S": T["shade"], "T": "#cfd6e6", "W": "#8a93a8"}
    p["armRwork"] = sprite(ARM_R_WORK, work, y=0, s=S)
    return p
