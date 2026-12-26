"""What works in the niche right now: a channel's Shorts by views, and its newest uploads by views (the trend).

Themes only, never titles or lines to copy. YouTube search returns nothing to scripts, so trends come from
what niche channels posted most recently (their Shorts tab lists newest first) and how it is doing.
"""
from __future__ import annotations

import html
import json
import re
import sys
import urllib.parse
import urllib.request

_ROW = re.compile(r'"accessibilityText": ?"(.+?), ([\d.,]+) ?(thousand|million|billion)? views - play Short"')
_MUL = {None: 1, "": 1, "thousand": 1_000, "million": 1_000_000, "billion": 1_000_000_000}


def parse_shorts(page: str) -> list[tuple[str, int]]:
    return [(t, int(float(n.replace(",", "")) * _MUL[m])) for t, n, m in _ROW.findall(page)]


_ITEM = re.compile(r"<item>.*?<title>(.*?)</title>(?:.*?<ht:approx_traffic>(.*?)</ht:approx_traffic>)?", re.S)
FEEDS = {"Google Trends US": "https://trends.google.com/trending/rss?geo=US",
         "Google News US": "https://news.google.com/rss?hl=en-US&gl=US&ceid=US:en"}
SEEDS = ("new year", "motivation", "discipline", "what if", "2027", "life lesson", "glow up", "habits")


def _get(url: str) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0", "Accept-Language": "en-US"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read().decode("utf-8", "replace")


def parse_feed(xml: str) -> list[str]:
    return [html.unescape(t) + (f" ({n})" if n else "") for t, n in _ITEM.findall(xml)]


def suggestions(seed: str) -> list[str]:
    q = urllib.parse.quote(seed)
    return json.loads(_get(f"https://suggestqueries.google.com/complete/search?client=firefox&ds=yt&q={q}"))[1]


def scan(handles: list[str]) -> None:
    """Print a broad trend scan; each source fails on its own without stopping the rest."""
    for name, url in FEEDS.items():
        print(f"## {name} ({url})")
        try:
            print("\n".join(f"- {x}" for x in parse_feed(_get(url))[:20]))
        except Exception as e:  # noqa: BLE001
            print(f"- unavailable: {e}")
    print("## YouTube search suggestions (what people type, no volumes)")
    for seed in SEEDS:
        try:
            print(f"- {seed}: " + " | ".join(suggestions(seed)[:8]))
        except Exception as e:  # noqa: BLE001
            print(f"- {seed}: unavailable: {e}")
    for handle in handles:
        try:
            rows = shorts(handle)
        except Exception as e:  # noqa: BLE001
            print(f"## @{handle}: unavailable: {e}")
            continue
        print(f"## @{handle}: trending now (newest 12 by views)")
        for title, views in rising(rows):
            print(f"{views:>12,}  {title}")
        print(f"## @{handle}: all-time best")
        for title, views in sorted(rows, key=lambda x: -x[1])[:10]:
            print(f"{views:>12,}  {title}")


def rising(shorts: list[tuple[str, int]], recent: int = 12) -> list[tuple[str, int]]:
    return sorted(shorts[:recent], key=lambda x: -x[1])


def shorts(handle: str) -> list[tuple[str, int]]:
    return parse_shorts(_get(f"https://www.youtube.com/@{handle.lstrip('@')}/shorts"))


if __name__ == "__main__":
    scan(sys.argv[1:])
