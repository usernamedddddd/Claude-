"""Writes lake_sword_1.json: In This Town, You Pull a Sword From the Lake, part 1."""
import json
from pathlib import Path

A = lambda who, act="idle", expr="neutral", **k: dict(who=who, act=act, expr=expr, **k)  # noqa: E731
C = lambda size, move, on="", yaw=0, pitch=6, **k: dict(size=size, move=move, on=on, yaw=yaw, pitch=pitch, **k)  # noqa: E731
F = lambda k, **o: dict(k=k, **o)  # noqa: E731
S = lambda set, cam, *actors, **k: dict(set=set, cam=cam, actors=list(actors), **k)  # noqa: E731
END = [0, 0, -11.5]  # the end of the dock

lines = [
 dict(text="In this town, when you turn thirteen, you pull a sword out of the lake.", emphasis=["sword"], sfx=[[0, "vine_boom"], [0.3, "splash"], [0.72, "sparkle"]], shots=[
  S("village", C("wide", "crane", "kai", 9, 5, high=6), A("kai", "shock", "sparkle", at=[-1.6, 0, -9], turn=172), props=[dict(weapon="kings", at=[2, -8, -22], rise=12.5, scale=2.1, over=0.5)],
    fx=[F("splash", at=[2, 0, -22], water=True, size=1.7, t=0.08), F("beam", at=[2, -1.6, -22], t=0.05)], light="day"),
  S("village", C("close", "push", "kai", 200, 0), A("kai", "cheer", "sparkle", at=[0, 0, -9], turn=180, wind=0.7), light="day", fx=[F("motes", color="#fff0b0")])]),
 dict(text="My brother Leon pulled out the Sword of Kings.", pause=0.8, emphasis=["kings"], sfx=[[0.1, "splash"], [0.5, "sword_clash"], [0.55, "sparkle"]], shots=[
  S("village", C("full", "orbit", "leon", 214, 2), A("leon", "pull", "determined", weapon="kings", at=END, turn=180), light="day", fx=[F("splash", at=[0, 0, -15], water=True, t=0.12), F("beam", on="leon", t=0.35), F("flash", t=0.33)]),
  S("village", C("medium", "push", "leon", 24, -8), A("leon", "raise", "proud", weapon="kings", at=[0, 0, -6], turn=10), light="day", fx=[F("beam", on="leon"), F("motes", color="#ffe08a")])]),
 dict(text="The whole village screamed his name.", sfx=[[0, "ding"]], shots=[
  S("village", C("full", "dolly", "", 0, 5, high=3.6), spot="square", light="day", crowd=dict(n=11, act="cheer", exprs=["sparkle", "laugh", "happy"], radius=5, **{"from": -80, "to": 80}), fx=[F("confetti")])]),
 dict(text="Then it was my turn. I pulled with everything I had.", pause=0.15, mood="suspense", emphasis=["everything"], sfx=[[0.05, "heartbeat"], [0.55, "riser"]], shots=[
  S("village", C("medium", "push", "kai", 215, -2), A("kai", "reach", "determined", weapon="broken", at=END, turn=180), light="day", fx=[F("splash", at=[0, 0, -14], water=True, size=0.4)]),
  S("village", C("close", "shake", "kai", 188, -8, amount=0.5), A("kai", "reach", "pain", weapon="broken", at=END, turn=180), light="day", fx=[F("lines", a=0.5)])]),
 dict(text="And I got a broken handle.", pause=0.6, emphasis=["broken", "handle"], sfx=[[0, "splash"], [0.5, "silence"], [0.62, "vine_boom"]], shots=[
  S("village", C("medium", "crash", "kai", 16, 0), A("kai", "look", "shocked", weapon="broken", at=[0, 0, -4], turn=6, swap=dict(t=0.62, expr="sad")), light="day", fx=[F("shake", t=0.5, a=0.5)])]),
 dict(text="That's not a sword! That's a spoon!", speaker="leon", emphasis=["spoon"], sfx=[[0.8, "pop"]], shots=[
  S("village", C("close", "push", "leon", 28, 0), A("leon", "point", "laugh", at=[0, 0, -2], turn=20), light="day")]),
 dict(text="And everybody laughed.", pause=0.5, sfx=[[0.4, "gasp_sting"]], shots=[
  S("village", C("full", "pull", "", 0, 3, high=3.4, shift=[0, 0, -2.4]), A("kai", "slump", "cry", weapon="broken", at=[0, 0, 1], turn=8), spot="square", light="day", crowd=dict(n=7, acts=["laugh", "point"], expr="laugh", radius=5.5, first=3, **{"from": -72, "to": 72}))]),
 dict(text="No sword, no home. Be gone by sunrise!", speaker="captain", mood="dramatic", emphasis=["gone"], sfx=[[0, "impact"]], shots=[
  S("village", C("medium", "push", "captain", 20, -8), A("captain", "point", "angry", at=[0, 0, 0], turn=12), spot="square", light="golden", crowd=dict(n=4, guards=True, act="idle", radius=5, **{"from": -50, "to": 50})),
  S("village", C("close", "push", "kai", -12, -14), A("kai", "slump", "cry", weapon="broken", at=[0, 0, 4]), spot="square", light="golden")]),
 dict(text="So that night, I made a promise.", mood="mystery", sfx=[[0.1, "heartbeat"]], shots=[
  S("village", C("wide", "rise", "kai", 4, 4), A("kai", "kneel", "sad", weapon="broken", at=[0, 0, -6], turn=10), light="night", fx=[F("motes", color="#9fd0ff", size=0.26)])]),
 dict(text="One day, this town will beg for me.", speaker="kai", emphasis=["beg"], sfx=[[0.75, "boom"]], shots=[
  S("village", C("close", "push", "kai", 22, 0), A("kai", "idle", "determined", weapon="broken", at=[0, 0, -8], turn=16, wind=0.8), light="night", fx=[F("motes", color="#9fd0ff", size=0.26)])]),
 dict(text="I trained with that handle every single day. And every time I lost a fight, it grew.", mood="epic", emphasis=["lost", "grew"], sfx=[[0.05, "sword_clash"], [0.24, "sword_clash"], [0.55, "impact"], [0.82, "sparkle"], [0.86, "vine_boom"]], shots=[
  S("meadow", C("full", "orbit", "kai", 42, 4), A("kai", "slash", "determined", weapon="broken", at=[1.6, 0, -3.6], turn=95), light="morning", fx=[F("sparks", at=[4, 3.4, -4], t=0.32, color="#fff0c0"), F("sparks", at=[4, 3.4, -4], t=0.85, color="#fff0c0")]),
  S("meadow", C("wide", "shake", "", 0, 5, high=2.6, shift=[-2.4, 0, 0]), A("kai", "fall", "pain", look="beaten", weapon="broken", at=[0.2, 0, 1], turn=62), A("knight", "slash", weapon="steel", at=[3.4, 0, -0.6], turn=-70), light="day", fx=[F("sparks", at=[1.6, 3.4, 0.5], t=0.05), F("dust", at=[-2.6, 0, 0], t=0.16), F("lines", len=0.4)]),
  S("meadow", C("medium", "push", "kai", 14, 3), A("kai", "look", "sparkle", look="beaten", weapon="half", at=[0, 0, 1], turn=6), light="golden", fx=[F("flash", t=0.12, color="#c8f8ff"), F("runes", on="kai", t=0.1, size=8), F("motes", color="#6cecff")])]),
 dict(text="Then, deep in the crystal cave, it woke up.", pause=0.6, mood="mystery", emphasis=["woke"], sfx=[[0.1, "drone"], [0.7, "riser"], [0.85, "explosion"]], shots=[
  S("cavern", C("wide", "push", "kai", 4, 4), A("kai", "walk", "neutral", look="beaten", weapon="half", at=[0, 0, 8], turn=180, move=0.6), fx=[F("motes", color="#6cecff", size=0.26)]),
  S("cavern", C("full", "push", "kai", 8, 0), A("kai", "power", "shocked", look="scarred", weapon="awakened", at=[0, 0, 0]), fx=[F("flash", color="#d8fbff", len=0.35), F("aura", on="kai"), F("runes", on="kai"), F("shake", a=0.6)])]),
 dict(text="It carved a scar across my eye, and told me the rule nobody tells you.", emphasis=["scar", "nobody"], sfx=[[0.1, "sword_clash"], [0.55, "heartbeat"]], shots=[
  S("cavern", C("extreme", "crash", "kai", 10, 0), A("kai", "stance", "angry", look="scarred", weapon="awakened", turn=6), fx=[F("flash", color="#d8fbff"), F("motes", color="#6cecff")]),
  S("cavern", C("full", "crane", "ghost", -14, 0), A("ghost", "idle", weapon="steel", at=[0, 1.2, -13]), fx=[F("runes", on="ghost", size=9), F("motes", color="#6cecff")])]),
 dict(text="The lake gives heroes a sword. It gives kings a seed.", speaker="ghost", emphasis=["kings", "seed"], sfx=[[0.85, "vine_boom"]], shots=[
  S("cavern", C("close", "push", "ghost", 16, -4), A("ghost", "talk", weapon="steel", at=[0, 1.2, -13]), fx=[F("motes", color="#6cecff")]),
  S("cavern", C("medium", "orbit", "kai", 0, -4), A("kai", "look", "shocked", look="scarred", weapon="awakened", at=[0, 0, 0], swap=dict(t=0.6, expr="determined")), fx=[F("runes", on="kai"), F("aura", on="kai", t=0.55)])]),
 dict(text="So the king sent his whole army.", pause=0.3, mood="epic", emphasis=["army"], sfx=[[0.1, "boom"]], shots=[
  S("castle", C("epic", "crane", "", -9, 3, high=23), spot="ranks", light="day")]),
 dict(text="A thousand soldiers pulled out a thousand swords.", pause=0.5, emphasis=["thousand"], sfx=[[0.35, "sword_clash"], [0.5, "sword_clash"], [0.65, "sword_clash"], [0.8, "sword_clash"]], shots=[
  S("castle", C("full", "dolly", "", 20, -4, high=4.2), spot="ranks", light="storm", fx=[F("motes", color="#ffb060", rise=2)]),
  S("castle", C("wide", "pull", "kai", 10, 5, shift=[0, 3.5, 0]), A("kai", "idle", "determined", look="awakened", weapon="awakened", at=[0, 0, 6], turn=180, wind=1), light="storm", fx=[F("motes", color="#ffb060", rise=2)])]),
 dict(text="And I pulled out one.", pause=0.9, emphasis=["one"], sfx=[[0.35, "silence"], [0.62, "explosion"], [0.62, "vine_boom"]], shots=[
  S("castle", C("full", "push", "kai", 186, -5), A("kai", "stance", "determined", look="awakened", weapon="awakened", at=[0, 0, 6], turn=180, wind=1.2, swap=dict(t=0.5, act="raise", expr="angry")), light="storm", fx=[F("flash", t=0.5, color="#d8fbff", len=0.3), F("aura", on="kai", t=0.5), F("runes", on="kai", t=0.5), F("shake", t=0.5, a=0.8)])]),
 dict(text="But the man leading them was my brother.", pause=1.0, mood="suspense", emphasis=["brother"], sfx=[[0.45, "gasp_sting"], [0.8, "vine_boom"]], shots=[
  S("castle", C("full", "crash", "leon", -12, -5), A("leon", "stance", "evil", look="commander", weapon="kings", at=[0, 0, -10], wind=1), light="storm", fx=[F("motes", color="#ffb060", rise=2)]),
  S("castle", C("close", "push", "kai", 192, 0), A("kai", "idle", "shocked", look="awakened", weapon="awakened", at=[0, 0, 6], turn=180, wind=1), light="storm")]),
 dict(text="Comment ONE for part two.", pause=0.3, emphasis=["one", "two"], sfx=[[0.1, "whoosh"]], shots=[
  S("castle", C("wide", "orbit", "", 78, 3, high=4.6, amount=0.5), A("kai", "stance", "determined", look="awakened", weapon="awakened", at=[0, 0, 5], turn=180, wind=1.2), A("leon", "stance", "evil", look="commander", weapon="kings", at=[0, 0, -6], wind=1.2), light="storm", fx=[F("motes", color="#ffb060", rise=2), F("aura", on="kai"), F("aura", on="leon", color="#ffb52e")])]),
]
ep = dict(slug="lake_sword_1", title="In This Town, You Pull a Sword From the Lake", series="lake_sword", label="The Lake Sword", part=1, mood="dramatic", lines=lines,
  voices={"": dict(voice="am_puck", pitch=1.04, style="dramatic"), "kai": dict(voice="am_puck", pitch=1.04, style="dramatic"), "leon": dict(voice="am_fenrir", style="funny"), "captain": dict(voice="bm_george", pitch=0.94), "ghost": dict(voice="am_adam", pitch=0.84, echo=True, style="dramatic")},
  thumb=dict(line=16, at=0.8, text="He got a broken sword"), end_card="Part 2 is next",
  caption="In this town, the lake decides who you are. He got a broken handle. (fictional story)", hashtags=["#inthistown", "#roblox", "#animation", "#storytime", "#fantasy"],
  pinned_comment="Whose side are you on: Kai or Leon?")
Path(__file__).with_suffix(".json").write_text(json.dumps(ep, indent=1) + "\n")
