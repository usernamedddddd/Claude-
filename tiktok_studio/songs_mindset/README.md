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

## What gets a channel paid (from "How I Monetized This YouTube Channel in 7 Days", mr miro)

- **Win the first second.** Beat 1 must show the struggle (a foe or a moving action), and its line is on screen
  from frame one. The model rejects a still opener. The number to watch is "stayed to watch" versus "swiped away".
- **Something new every 10-15 seconds.** Beats change every 6.2 s; vary scene, action and foe every beat or two.
- **One lane.** Keep each channel on one topic so YouTube knows who to show it to.
- **No mass-produced look.** YouTube refuses "reused" or templated AI content. Every script is written fresh
  around one idea, with its own scenes and lines; never reuse a script's structure line for line.
- **Titles say what people search** ("Stop comparing yourself"), and title, thumbnail and description together
  must make people want to click. Hashtags matter little.
- **Quality over quantity.** One good video a day; never delete and re-upload a video.
- If a monetization review says "reused content", appeal within 21 days with a short unlisted video that shows
  how the videos are made.
