"""Caption chunks: a few words at a time, each chunk held on screen until the next one starts."""
from __future__ import annotations


def chunks(words: list[dict], max_words: int = 3, max_chars: int = 18) -> list[dict]:
    out, cur = [], []
    for wd in words:
        if cur and (len(cur) >= max_words or len(" ".join(x["word"] for x in cur + [wd])) > max_chars):
            out.append(cur)
            cur = []
        cur.append(wd)
        if wd["word"][-1:] in ".!?":
            out.append(cur)
            cur = []
    if cur:
        out.append(cur)
    res = [{"words": c, "start": c[0]["start"], "end": c[-1]["end"]} for c in out]
    for a, b in zip(res, res[1:]):
        a["end"] = b["start"]
    return res


def chunk_at(chs: list[dict], t: float) -> dict | None:
    for c in chs:
        if c["start"] <= t < c["end"]:
            return c
    return chs[-1] if chs and t >= chs[-1]["start"] else None


def active_word(chunk: dict, t: float) -> int:
    """Index of the word being said; between words the last spoken one stays lit."""
    i = 0
    for k, wd in enumerate(chunk["words"]):
        if wd["start"] <= t:
            i = k
    return i
