# Mindset shorts

Wordless motivational shorts in the "glowing figure versus labelled struggles" genre. Original scripts only:
never copy another channel's titles, lines or characters, and never name a real person, brand or game.

- One `MindsetShort` JSON per video (`studio/mindset/models.py`). 12-15 beats of 6.2 s, so 74-93 s.
  Each video must run over 61 s (TikTok Creator Rewards) and under 120 s; the model and QA enforce this.
- One short line per beat (max 48 characters), plain words, building to a final call to action.
- Arc: the struggle, the low point (kneel/fall), the rise, the climb, the payoff on the cliff.
- Music is the original instrumental from `generate_music`; there is no narration.
- Render: `python -m studio.cli mindset songs_mindset/<slug>.json` writes `out_mindset/<slug>/<slug>.mp4`.
- `queue.json` is the posting calendar: one entry a day, posted at 12:37 PM US Central.
  The save page (https://claude.ai/artifact/LvNFwNcBtVwzjRCSKC7cCx) serves each `<slug>.mp4` and reads
  `mindset.json`, a copy of `queue.json`.
