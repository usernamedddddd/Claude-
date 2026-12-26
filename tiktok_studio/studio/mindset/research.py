"""Which Shorts work for a channel in the niche: titles and views, best first, to pick themes (never to copy)."""
from __future__ import annotations

import re
import sys
import urllib.request

_ROW = re.compile(r'"accessibilityText": ?"(.+?), ([\d.,]+) ?(thousand|million|billion)? views - play Short"')
_MUL = {None: 1, "": 1, "thousand": 1_000, "million": 1_000_000, "billion": 1_000_000_000}


def parse_shorts(page: str) -> list[tuple[str, int]]:
    return [(t, int(float(n.replace(",", "")) * _MUL[m])) for t, n, m in _ROW.findall(page)]


def top_shorts(handle: str, n: int = 15) -> list[tuple[str, int]]:
    req = urllib.request.Request(f"https://www.youtube.com/@{handle.lstrip('@')}/shorts",
                                 headers={"User-Agent": "Mozilla/5.0", "Accept-Language": "en-US"})
    with urllib.request.urlopen(req, timeout=30) as r:
        page = r.read().decode("utf-8", "replace")
    return sorted(parse_shorts(page), key=lambda x: -x[1])[:n]


if __name__ == "__main__":
    for title, views in top_shorts(sys.argv[1]):
        print(f"{views:>12,}  {title}")
