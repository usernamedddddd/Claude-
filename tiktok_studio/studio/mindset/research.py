"""What works in the niche right now: a channel's Shorts by views, and its newest uploads by views (the trend).

Themes only, never titles or lines to copy. YouTube search returns nothing to scripts, so trends come from
what niche channels posted most recently (their Shorts tab lists newest first) and how it is doing.
"""
from __future__ import annotations

import re
import sys
import urllib.request

_ROW = re.compile(r'"accessibilityText": ?"(.+?), ([\d.,]+) ?(thousand|million|billion)? views - play Short"')
_MUL = {None: 1, "": 1, "thousand": 1_000, "million": 1_000_000, "billion": 1_000_000_000}


def parse_shorts(page: str) -> list[tuple[str, int]]:
    return [(t, int(float(n.replace(",", "")) * _MUL[m])) for t, n, m in _ROW.findall(page)]


def rising(shorts: list[tuple[str, int]], recent: int = 12) -> list[tuple[str, int]]:
    return sorted(shorts[:recent], key=lambda x: -x[1])


def shorts(handle: str) -> list[tuple[str, int]]:
    req = urllib.request.Request(f"https://www.youtube.com/@{handle.lstrip('@')}/shorts",
                                 headers={"User-Agent": "Mozilla/5.0", "Accept-Language": "en-US"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return parse_shorts(r.read().decode("utf-8", "replace"))


if __name__ == "__main__":
    for handle in sys.argv[1:]:
        rows = shorts(handle)
        print(f"## @{handle}: trending now (newest 12 by views)")
        for title, views in rising(rows):
            print(f"{views:>12,}  {title}")
        print(f"## @{handle}: all-time best")
        for title, views in sorted(rows, key=lambda x: -x[1])[:10]:
            print(f"{views:>12,}  {title}")
