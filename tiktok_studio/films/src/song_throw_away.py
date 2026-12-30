"""Song breakdown: Throw Away by Future. Facts checked Dec 30 2026 against the pages in `sources`.
No source quotes Future on who the song is about, so that part is labelled as a theory. No lyrics are quoted."""
from studio.film.dsl import film

HER = dict(name="Her", skin="#A66F4C", hair="#2A1712", hair_style="long", outfit="#C8324F", shirt="#C8324F", accent="#F2C14E", outfit_type="dress")
FUTURE = dict(name="Future", skin="#7A4A30", hair="#1C120E", hair_style="locs", face="beard", outfit="#26222F", shirt="#26222F", accent="#D9D3E6", outfit_type="jacket",
              pants="#23283A", shoes="#F4F0E6", wear=["glasses", "chain"], long_sleeves=True)
PRODUCER = dict(name="Producer", skin="#9A623F", hair="#1A1210", hair_style="short", outfit="#F2A93B", shirt="#F2A93B", accent="#E8503A", outfit_type="hoodie",
                pants="#2C4A6E", shoes="#EDE8DE", accessory="headphones", long_sleeves=True)
LOOKS = {"Future": {"bare": dict(outfit="#3A5470", shirt="#3A5470", outfit_type="hoodie", wear=[], pants="#2B2F42"),
                    "star": dict(outfit="#7A2BD0", shirt="#7A2BD0", accent="#F4EFFF")}}

film("song_throw_away", [FUTURE, HER, PRODUCER, FUTURE | LOOKS["Future"]["bare"] | dict(name="Future2")], [
("This Future song is really two songs. And the second one gives him away.", ["two", "second"], ["boom"], [
 "vinyl|Future,hips,smug|low_angle,crash_zoom,Future|portal_glow|dust", "vinyl||medium,push_in|portal_glow|dust|split", "vinyl|Future:bare,sad,sad|close,push_in,Future|night_blue|dust"]),
("It's called Throw Away. October 2014, on the mixtape Monster.", ["Throw", "Away"], ["pop"], [
 "dream||medium,push_in|portal_glow|dust|bin", "dream||medium,push_in|portal_glow|dust|tape: MONSTER / 2014"]),
("Nard and B made the beat. Metro Boomin was executive producer of the whole tape.", ["beat"], ["ding"], [
 "studio|Producer,faders,happy;^Future,headphones,smug|medium,push_in,Producer|warm_interior", "studio|Producer,headphones,happy|close,orbit,Producer|warm_interior"]),
("Part one is all ego. He talks about women like they mean nothing to him.", ["ego"], ["impact"], [
 "stage|Future:star,rap,smug|low_angle,push_in,Future|portal_glow|confetti", "penthouse|Future:star,talk,smug|medium,orbit,Future|warm_interior|money", "penthouse|Future:star,hips,smug|close,push_in,Future|warm_interior"]),
("Big talk. Steady drums. A man with his guard all the way up.", ["guard"], ["pop"], [
 "stage|Future:star,rap,angry|medium,orbit,Future|alarm_red|sparks", "penthouse|Future:star,dance,smug|medium,dolly,Future|portal_glow|money"]),
("Then, about halfway in, the beat switches.", ["switches"], ["silence"], [
 "vinyl|Future,look_around,shocked|wide,orbit,Future|alarm_red|shake,dust|big: BEAT / SWITCH"]),
("Everything slows down. He stops rapping, and starts to sing.", ["slows", "sing"], ["boom"], [
 "street|Future:bare,walk,sad|medium,track,Future|night_blue|rain", "studio|Future:bare,sing,sad|medium,push_in,Future|night_blue|dust"]),
("The big talk is gone. He sounds angry at himself. He wants her back.", ["himself", "back"], ["riser"], [
 "studio|Future:bare,cover,sad|close,push_in,Future|night_blue|dust", "street|Future:bare,reach,sad;^Her,idle,sad|medium,push_in,Future|night_blue|rain", "dream||medium,push_in|night_blue|dust|broken"]),
("So who is she? That year, his engagement to Ciara had ended.", ["who"], ["ding"], [
 "dream||medium,push_in|portal_glow|dust|question", "dream||medium,orbit|night_blue|dust|ring"]),
("[theory] Critics connected the two right away. But the magazine XXL noted it was never confirmed.", ["never"], ["pop"], [
 "dream||medium,push_in|warm_interior|dust|paper: REVIEW / Is it / her?", "penthouse|Future:bare,phone,sad|close,push_in,Future|night_blue"]),
("[take] Now look at the title again. At first, it sounds like he's throwing her away.", ["title"], ["whoosh"], [
 "vinyl|Future,point,smug|medium,dolly,Future|portal_glow|dust|big: THROW / AWAY", "vinyl|Future,hips,smug|close,push_in,Future|portal_glow"]),
("[take] By the end, it sounds like he threw away the best thing he had.", ["best"], ["silence"], [
 "street|Future:bare,sad,sad|wide,pull_out,Future|night_blue|rain", "dream||close,push_in|night_blue|dust|bin"]),
("[take] Part one is the mask. Part two is the man under it.", ["mask", "man"], ["boom"], [
 "dream||medium,push_in|portal_glow|dust|mask", "vinyl|Future:bare,unmask,sad|close,push_in,Future|portal_glow|dust"]),
("So, which half do you believe?", ["which"], ["riser"], [
 "vinyl|Future,hips,smug;Future2,sad,sad|medium,orbit|portal_glow|dust|split"]),
], style="music", song="Throw Away", artist="Future", title="The Future song that is secretly two songs", hook="This Future song is really two songs.", music_mood="emotional",
sets=dict(vinyl="vinyl", dream="dream", studio="studio", stage="stage", penthouse="penthouse", street="street"), looks=LOOKS,
sources=["https://en.wikipedia.org/wiki/Monster_(mixtape)", "https://www.xxlmag.com/future-monster-mixtape-review/", "https://www.slantmagazine.com/music/future-monster/",
         "https://www.billboard.com/articles/columns/the-juice/6297000/future-monster-mixtape-listen", "https://www.hotnewhiphop.com/24918-review-future-s-monster-news",
         "https://www.georgetownindy.com/post/toxic-drake-future-and-the-male-rap-persona"],
caption="Throw Away by Future starts as ego and ends as a confession. Which half do you believe?",
hashtags=["future", "throwaway", "monster", "metroboomin", "behindthesong", "songstory", "songbreakdown", "rap", "musicfacts"])
