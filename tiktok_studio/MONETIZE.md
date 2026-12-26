# Channel playbook (TikTok, Facebook Reels, YouTube Shorts)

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
