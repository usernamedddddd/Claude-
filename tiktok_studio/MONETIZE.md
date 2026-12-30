# Channel playbook (TikTok, Facebook Reels, YouTube Shorts)

**`DAILY.md` is the current daily routine (Dec 26 2026): Claude makes, checks and posts every video. It wins over this file.**

The owner's reference videos below define how every channel is run, for every format (mindset shorts, song
stories, What If films). Each new format or change follows this playbook: hook in the first second, original
content only, one video a day per lane, 61-120 s, titles people search, weekly numbers check.

Mixed from the reference videos the owner picked:
- A: "How I Monetized This YouTube Channel in 7 Days" (mr miro, youtu.be/xKDHbRca_gk). Transcript read.
- E: "The $30K/Month AI Faceless Shorts Method Nobody's Talking About" (Sanji Nai-Chien, youtu.be/iJiBJAJRRkk).
  Transcript read.
- F: "How I Make $24,937/mo Posting YouTube Shorts (Using Claude AI)" (TikTok repost by tubemonetix of
  Kellan Henneberry, vt.tiktok.com/ZSt8js8a9). Transcript read. Same method as E. New facts: about half of Shorts
  views qualify, at about $0.42 RPM in the US (1M views is roughly $200); post one a day without missing days.
- B: "$67,392 in 30 days with 1 AI faceless channel using Claude AI" (youtu.be/ceWbWQUYKZc), C (youtu.be/zXE_PpJ5WUc)
  and D: "Claude + YouTube = $30K/Month Faceless Channel" (George Clicks, youtu.be/x4GO4oa3USs). YouTube's bot check
  blocked these three transcripts, so nothing from them is used yet.

## The daily loop (all three platforms)

1. **Trends (every day, owner's rule):** `python -m studio.mindset.research <handle> ...` lists what niche
   channels posted most recently ranked by views (trending now) and their all-time best. Output goes to
   `songs_mindset/research.txt`. Each new video takes its theme from what is trending now. Queued videos whose
   theme has gone cold are moved back in the queue. (YouTube search returns nothing to scripts, so trends come
   from the channels' newest uploads.) The themes that win (crowd, comfort, discipline, revenge-as-success) steer which ideas get made.
   Titles and lines are never copied.
2. **Idea (from A):** owner ideas come first (comment one on the save page). Otherwise a fresh theme. A test fails
   if any title or line repeats across scripts.
3. **Hook (from A and E):** the first frame shows the struggle and a two-line hook with one keyword in teal
   (`*keyword*` in the script). A still opener is rejected by the model.
4. **Hold attention (from A):** a new scene, action or foe every 6 s; 61-120 s total (TikTok pays only over 1 min).
5. **Render and check:** QA (size, length) plus a frame sheet looked at before it ships.
6. **Post one a day at 12:37 PM, every day (A and E agree on consistency; A: quality over quantity, never
   re-upload).** Same video and caption to TikTok, Facebook Reels and YouTube Shorts. The music is original, so
   YouTube and Facebook can pay for it.
7. **Learn (weekly):** each Sunday the owner comments "stayed to watch" % for the week's Shorts on the save page;
   the next scripts lean toward what held.

**Not used from E and F:** ranking compilations of other people's TikTok clips. A shows YouTube rejects that as reused
content, and the clips belong to other creators. The vidIQ connector is replaced by the free research script.

## A's seven steps, and how this studio runs each one

| # | Step | How it runs here | Who |
|---|------|------------------|-----|
| 1 | Warm up a new account for 2-3 days (watch, like, comment in the niche, no posting) | Only for a brand-new account; the current ones are past this | Owner |
| 2 | One lane per channel | Each channel gets one format (see Lanes) | Owner picks, studio follows |
| 3 | Give value in every video | Every mindset short ends on a usable takeaway; song stories teach real facts with sources | Studio |
| 4 | Human fingerprint | Owner ideas come first: comment an idea on the save page and the next daily run builds it. Scripts are written fresh; a test fails if a title or line repeats | Owner + studio |
| 5 | Win the first second; watch "stayed to watch" vs "swiped away" | The first beat must show the struggle and its line from frame one (enforced by the model). Each Sunday the owner comments that week's numbers; the daily job leans toward what held | Studio + owner |
| 6 | Before applying, look at the channel like a stranger | Run the audit below once the thresholds are near | Owner |
| 7 | If rejected for "reused content", appeal within 21 days | Studio renders a short unlisted "how these are made" video for the appeal | Studio, on request |

Not worth doing (his "myths"): exact posting times, posting several times a day, hashtag tricks, deleting and
re-uploading. Title, thumbnail and description together decide the click; put the words people search in the title.

## Trend-driven rules (owner's workflow file, Dec 26 2026; these win over anything above)

The owner's file "Claude Trend-Driven Faceless YouTube Studio" sets these rules for every channel:

- **No fixed niche.** Each video's topic comes from trend evidence, not a preset category. What stays the same is the
  look and quality: the glowing figure, the two-line hook with a teal keyword, original music, honest titles.
  After about 30 uploads, check the numbers for topic clusters that pull the right viewers; suggest a focus only
  if the data shows one. (This replaces A's "pick one lane".)
- **Scan.** Every daily run, and whenever the owner asks for ideas, gather signals from several free sources:
  Google Trends daily RSS (US), Google News top stories, YouTube search suggestions, and the newest uploads of
  channels in each area (`studio.mindset.research`). Reddit and TikTok trend pages block scripts, so they are
  not used. Save a dated report with source links to `research/daily_scans/YYYY-MM-DD.md`. Never invent
  statistics. One viral post is not a trend: look for two or more signals. Label each trend as emerging,
  rising, at its peak or declining.
- **Score.** Rate each idea 1-10 on momentum, demand, timing, competition, differentiation, faceless fit,
  production speed, retention, monetization fit and risk. `studio/mindset/score.py` holds the weights; risk counts
  against. List 10 ideas when the evidence supports it, pick the top three, and say so when nothing is strong.
  A score ranks ideas; it never predicts views or income.
- **Skip.** Deaths, wars, disasters and named real people: they are sensitive, need footage, and need
  fact-checking that a faceless Short cannot carry. Skip anything that needs other people's clips, footage,
  music or art.
- **Timing.** A timely topic gets a queue date while it is still rising (New Year topics post before Jan 2).
- **Free tools stand in for paid ones.** These replace the file's suggestions: local Kokoro TTS for ElevenLabs
  (when narration is needed), the studio's Python renderer plus FFmpeg for Remotion, the studio's word aligner
  for WhisperX, and the research script plus search suggestions for VidIQ. Nothing paid is used without the
  owner's OK.
- **Approval.** The owner asked for full automation, so topics and scripts are made without asking each time.
  The owner is still the final check. Each video is posted by hand from the save page after the owner watches
  it, and nothing is posted by the job itself. Skip or swap a video by commenting on the save page.
- **Before posting:** the topic has current evidence, nothing is copied, the art and music are original, it is not
  a repeat of an earlier template, the title matches the video, and the owner has watched it. YouTube's
  altered-content label is not needed: the videos are plainly animated and show no real people or events.
- **Learn.** Sunday numbers go next to each video's trend hypothesis in the scan reports, so the scoring learns
  which signals were right.

## Lanes

Recommended: YouTube Shorts and Facebook Reels carry the mindset shorts only (original music, so they can earn).
TikTok carries song stories and mindset shorts. Song stories use real songs, which YouTube and Facebook will not pay for.

## Thresholds (checked Dec 2026)

- YouTube Partner Program today: 1,000 subscribers plus 4,000 watch hours in 12 months, or 10M Shorts views in 90 days.
- From Feb 1, 2027, for new applicants: 1,000 subscribers plus 8,000 watch hours, or 20M Shorts views in 90 days.
  Channels accepted before then keep their status. Applying before Feb 1 matters.
- TikTok Creator Rewards: videos over 1 minute (every mindset short and song story now runs 61-120 s).

## Before applying (what the reviewer looks at)

1. The channel's main theme.
2. The most viewed videos.
3. The newest videos.
4. The videos with the most watch time.
5. Titles, thumbnails and descriptions.
6. The About section.

Also: two-step verification on the Google account, no community-guideline strikes, an AdSense account.
Apply in YouTube Studio: Earn, Apply now, accept terms, connect AdSense. Review usually takes about a month.
