"""Song breakdown: Ms. Jackson by OutKast. Facts checked Jan 1 2027 against the pages in `sources`; each has two.
Left out because sources disagree: whether the track samples Strawberry Letter 23. Badu's 2025 doubt is in the script. No lyrics are quoted."""
from studio.film.dsl import film

ANDRE = dict(name="Andre", skin="#8A5A3C", hair="#1B1512", hair_style="curly", outfit="#2F9E6E", shirt="#2F9E6E", accent="#F4E3C1", outfit_type="hoodie",
             pants="#2B3A55", shoes="#F4F0E6", long_sleeves=True)
BIG = dict(name="Big", skin="#9A623F", hair="#1A1210", hair_style="short", face="beard", outfit="#3A6FD8", shirt="#3A6FD8", accent="#E8503A", outfit_type="jacket",
           pants="#23263A", shoes="#EDE8DE", accessory="cap", wear=["chain"], long_sleeves=True)
SINGER = dict(name="Singer", skin="#A66F4C", hair="#2A1712", hair_style="bun", outfit="#7B4FC0", shirt="#7B4FC0", accent="#F2C14E", outfit_type="dress")
MOM = dict(name="Mom", skin="#9A6645", hair="#D8D8D8", hair_style="bun", outfit="#D94F70", shirt="#D94F70", accent="#F2C14E", outfit_type="dress", wear=["glasses"])
LOOKS = {"Andre": {"star": dict(outfit="#F2A93B", shirt="#F2A93B", accent="#7A2BD0", outfit_type="jacket")},
         "Big": {"worn": dict(outfit="#4B4F6B", shirt="#4B4F6B", outfit_type="hoodie", accessory="none", wear=[])},
         "Singer": {"later": dict(outfit="#2F8F83", shirt="#2F8F83")},
         "Mom": {"fan": dict(outfit="#F2A93B", shirt="#F2A93B", accent="#D7263D", wear=["glasses", "headphones"])}}

film("song_ms_jackson", [ANDRE, BIG, SINGER, MOM], [
("This number one rap hit is an apology to somebody's mother.", ["apology", "mother"], ["boom"], [
 "stage|Andre:star,rap,sad|low_angle,crash_zoom,Andre|portal_glow|sparks", "vinyl|Mom,hips,angry|medium,push_in,Mom|golden_hour|dust"]),
("It's Ms. Jackson, by OutKast, from the year 2000.", ["Jackson"], ["pop"], [
 "vinyl|Andre:star,hips,smug;Big,point,smug|medium,orbit|portal_glow|dust", "dream||medium,push_in|portal_glow|dust|tape: OUTKAST / 2000"]),
("It started at home. André 3000 wrote it on an acoustic guitar.", ["home", "guitar"], ["ding"], [
 "bedroom|Andre,look_around,neutral|medium,push_in,Andre|warm_interior", "dream||medium,orbit|warm_interior|dust|paper: NEW SONG / guitar / + voice"]),
("He and the singer Erykah Badu had a child together. Then they broke up.", ["broke"], ["silence"], [
 "street|Andre,idle,happy;Singer,idle,happy|medium,push_in|golden_hour", "dream||medium,push_in|night_blue|dust|broken"]),
("André told a newspaper he'd probably never say sorry to Erykah's mom in person. But music gave him the chance.", ["never", "music"], ["pop"], [
 "apartment|Andre,phone,sad|medium,push_in,Andre|warm_interior", "street|Andre,reach,sad;^Mom,idle,angry|medium,dolly,Andre|night_blue", "studio|Andre,sing,sad|close,push_in,Andre|warm_interior|dust"]),
("There was no real Ms. Jackson. OutKast made the name up.", ["name"], ["whoosh"], [
 "dream||medium,push_in|portal_glow|dust|question", "studio|Big,talk,smug;^Andre,headphones,happy|medium,orbit,Big|warm_interior"]),
("That way, it speaks to every grandmother stuck in the middle of a breakup.", ["every", "middle"], ["riser"], [
 "vinyl|Mom,look_around,sad|medium,push_in,Mom|golden_hour|dust", "dream||medium,orbit|portal_glow|dust|heart"]),
("Now listen to the drums. They feel strange, because some of them are playing backwards.", ["drums", "backwards"], ["ding"], [
 "studio|Andre,faders,neutral|medium,dolly,Andre|portal_glow|dust", "dream||medium,push_in|portal_glow|shake,dust|big: DRAW / KCAB", "studio|Big,headphones,shocked|close,push_in,Big|portal_glow"]),
("And you hear two sides. André sounds sorry. Big Boi sounds hurt, and fed up.", ["sorry", "hurt"], ["impact"], [
 "stage|Andre:star,sing,sad|medium,push_in,Andre|night_blue|dust", "stage|Big:worn,rap,angry|low_angle,push_in,Big|alarm_red|sparks"]),
("In February 2001, it became OutKast's first number one.", ["first"], ["boom"], [
 "stage|Andre:star,celebrate,happy;Big,celebrate,happy|wide,push_in|golden_hour|confetti", "dream||medium,push_in|portal_glow|confetti|big: NO. / 1"]),
("And Erykah's mom? Badu said she bought a Ms. Jackson license plate. And the mug. And the headband.", ["license", "mug", "headband"], ["ding"], [
 "apartment|Mom:fan,hips,smug|medium,push_in,Mom|golden_hour", "dream||medium,push_in|golden_hour|confetti|paper: LICENSE / MS / JACKSON", "penthouse|Mom:fan,dance,happy|medium,orbit,Mom|golden_hour|confetti"]),
("But in 2025, Badu said she doesn't think the song was really about her.", ["2025", "really"], ["silence"], [
 "penthouse|Singer:later,talk,happy|medium,push_in,Singer|warm_interior", "dream||medium,orbit|night_blue|dust|question"]),
("[take] Maybe that's why it lasts. Everybody knows a Ms. Jackson.", ["Everybody"], ["whoosh"], [
 "dream||medium,push_in|portal_glow|dust|record: MS. J", "vinyl|Andre:star,dance,happy;^Mom:fan,dance,happy|medium,orbit,Andre|portal_glow|dust"]),
("So, who do you owe an apology to?", ["you"], ["riser"], [
 "stage|Andre:star,point,smug|medium,push_in,Andre|golden_hour|sparks"]),
], style="music", song="Ms. Jackson", artist="OutKast", title="The rap hit that says sorry to somebody's mom", hook="This number one rap hit is an apology to somebody's mother.", music_mood="emotional",
sets=dict(vinyl="vinyl", dream="dream", studio="studio", stage="stage", penthouse="penthouse", street="street", bedroom="bedroom", apartment="apartment"), looks=LOOKS,
sources=["https://au.rollingstone.com/music/music-features/outkast-ms-jackson-podcast-erykah-badu-65744",
         "https://stereogum.com/2198668/the-number-ones-outkasts-ms-jackson/columns/the-number-ones",
         "https://www.songfacts.com/facts/outkast/ms-jackson", "https://www.wikiwand.com/en/articles/Ms_Jackson",
         "https://www.okayplayer.com/news/stankonia-15th-anniversary-meet-the-real-ms-jackson-erykah-badu-mother-interview.html",
         "https://dallasnews.com/arts-entertainment/music/2016/11/29/outkast-s-ms-jackson-was-a-hit-but-did-it-impress-erykah-badu-s-mom",
         "https://www.complex.com/music/a/jaelaniturnerwilliams/erykah-badu-says-her-mother-thinks-outkast-song-ms-jackson-is-about-her",
         "https://thegrio.com/2025/10/24/erykah-badu-says-outkasts-ms-jackson-might-not-be-about-her-mom-people-say-it-but-i-dont-think-so"],
caption="Ms. Jackson is OutKast saying sorry to somebody's mom. Who do you owe an apology to?",
hashtags=["outkast", "msjackson", "andre3000", "bigboi", "erykahbadu", "behindthesong", "songstory", "songbreakdown", "musicfacts"])
