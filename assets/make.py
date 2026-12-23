#!/usr/bin/env python3
import os, sys, json, datetime as dt
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import builder as b
from card import build_svg
import anim

def main():
    token = os.environ.get("GITHUB_TOKEN")
    try:
        days = b.from_api(token) if token else b.from_page()
    except Exception as e:
        raise SystemExit(f"contribution fetch failed, leaving existing SVGs alone: {e}")
    st = b.stats(days, dt.datetime.now(dt.timezone(dt.timedelta(hours=5, minutes=30))).date())
    print(json.dumps(st))
    out = HERE
    for th in ("light", "dark"):
        open(os.path.join(out, f"eagle-{th}.svg"), "w").write(build_svg(th, st))

if __name__ == "__main__":
    main()
