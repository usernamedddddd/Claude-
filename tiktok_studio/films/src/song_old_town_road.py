"""Song breakdown: Old Town Road by Lil Nas X. Facts checked Dec 31 2026 against the pages in `sources`; each has two.
Left out because sources disagree or stand alone: the month the beat was bought, how long the beat took. No lyrics are quoted."""
from studio.film.dsl import film

NAS = dict(name="Nas", skin="#8A5A3C", hair="#1B1512", hair_style="short", outfit="#4B7BC4", shirt="#4B7BC4", accent="#F2C14E", outfit_type="hoodie",
           pants="#2B2F42", shoes="#F4F0E6", long_sleeves=True)
KIO = dict(name="Kio", skin="#E9C2A0", hair="#3A2A20", hair_style="swoop", outfit="#F2A93B", shirt="#F2A93B", accent="#E8503A", outfit_type="hoodie",
           pants="#2C4A6E", shoes="#EDE8DE", accessory="headphones", long_sleeves=True)
BILLY = dict(name="Billy", skin="#EBC3A3", hair="#5A4030", hair_style="swoop", face="beard", outfit="#6B4A32", shirt="#6B4A32", accent="#3B2618", outfit_type="jacket",
             pants="#2F3A5A", shoes="#5A3A24", accessory="cowboy_hat", long_sleeves=True)
LOOKS = {"Nas": {"star": dict(outfit="#E8457A", shirt="#E8457A", accent="#F4E3C1", outfit_type="jacket", accessory="cowboy_hat")},
         "Kio": {"home": dict(outfit="#5E86C1", shirt="#5E86C1", accessory="none")}}

film("song_old_town_road", [NAS, KIO, BILLY], [
("This number one hit cost fifty dollars to make.", ["fifty", "dollars"], ["boom"], [
 "country|Nas:star,rap,happy|low_angle,crash_zoom,Nas|golden_hour|money", "dream||medium,push_in|portal_glow|money|big: ONLY / $50"]),
("It's Old Town Road, by Lil Nas X.", ["Old", "Town", "Road"], ["pop"], [
 "vinyl|Nas:star,hips,smug|medium,orbit,Nas|golden_hour|dust|record: OTR"]),
("Start with the beat. A young Dutch producer called YoungKio built it from something YouTube recommended.", ["beat", "YouTube"], ["ding"], [
 "studio|Kio,faders,happy|medium,push_in,Kio|warm_interior", "bedroom|Kio:home,look_around,happy|medium,dolly,Kio|warm_interior", "studio|Kio,headphones,smug|close,orbit,Kio|warm_interior"]),
("It was a Nine Inch Nails track. He had never heard of the band.", ["never"], ["pop"], [
 "dream||medium,push_in|night_blue|dust|record: NIN", "studio|Kio,talk,shocked|close,push_in,Kio|warm_interior"]),
("He put the beat online. Lil Nas X leased it for thirty dollars, the cheapest deal there was.", ["thirty", "cheapest"], ["ding"], [
 "dream||medium,orbit|portal_glow|dust|tape: BEAT / FOR SALE", "bedroom|Nas,phone,happy|medium,push_in,Nas|warm_interior", "dream||medium,push_in|warm_interior|dust|paper: LEASE / $30"]),
("Then he paid twenty more for studio time, and recorded it in under an hour.", ["twenty", "hour"], ["whoosh"], [
 "studio|Nas,sing,happy|medium,dolly,Nas|warm_interior|dust", "studio|Nas,rap,happy|close,push_in,Nas|portal_glow"]),
("YoungKio had no idea. He found out when somebody tagged him in a meme.", ["idea", "meme"], ["pop"], [
 "bedroom|Kio:home,phone,neutral|medium,push_in,Kio|warm_interior", "bedroom|Kio:home,recoil,shocked|close,crash_zoom,Kio|warm_interior"]),
("Then the song landed on Billboard's country chart. And Billboard took it off.", ["country", "off"], ["silence"], [
 "country|Nas:star,celebrate,happy|low_angle,push_in,Nas|golden_hour|confetti", "dream||medium,push_in|alarm_red|shake,dust|paper: COUNTRY / REMOVED"]),
("They said it didn't have enough of today's country music in it.", ["enough"], ["impact"], [
 "street|Nas:star,hips,sad|medium,push_in,Nas|night_blue", "dream||medium,orbit|night_blue|dust|question"]),
("Critics asked if race played a part. Billboard said no, it was about the sound.", ["race", "sound"], ["pop"], [
 "street|Nas:star,look_around,neutral|medium,push_in,Nas|golden_hour", "dream||medium,push_in|warm_interior|dust|paper: BILLBOARD / About the / sound"]),
("In April, country star Billy Ray Cyrus jumped on a remix.", ["remix"], ["riser"], [
 "country|Nas:star,dance,happy;Billy,sing,happy|wide,push_in|golden_hour|sparks", "studio|Billy,sing,happy;^Nas:star,headphones,happy|medium,orbit,Billy|warm_interior"]),
("It went to number one, and stayed there for nineteen weeks. At the time, that was a record.", ["nineteen", "record"], ["boom"], [
 "country|Nas:star,celebrate,happy;Billy,celebrate,happy|wide,push_in|golden_hour|confetti", "dream||medium,push_in|portal_glow|confetti|big: 19 / WEEKS", "vinyl|Nas:star,dance,smug|medium,orbit,Nas|golden_hour|dust"]),
("[take] Getting kicked off one chart may have helped it win the biggest one.", ["biggest"], ["whoosh"], [
 "penthouse|Nas:star,hips,smug|medium,dolly,Nas|golden_hour|money", "penthouse|Nas:star,talk,smug|close,push_in,Nas|golden_hour"]),
("So you tell me. Is it country, rap, or both?", ["country", "rap", "both"], ["riser"], [
 "country|Nas:star,point,smug|medium,push_in,Nas|golden_hour|sparks", "vinyl|Nas:star,hips,smug|medium,push_in,Nas|golden_hour|dust|question"]),
], style="music", song="Old Town Road", artist="Lil Nas X", title="Old Town Road cost $50 to make", hook="This number one hit cost fifty dollars to make.", music_mood="chill",
sets=dict(vinyl="vinyl", dream="dream", studio="studio", penthouse="penthouse", street="street", bedroom="bedroom", country="stage#ffb03c#ff6a3c"), looks=LOOKS,
sources=["https://en.wikipedia.org/wiki/Old_Town_Road", "https://ca.news.yahoo.com/lil-nas-x-grammy-nominated-160003799.html",
         "https://musicradar.com/news/lil-nas-x-says-he-paid-just-dollar50-to-record-old-town-road",
         "https://billboard.com/articles/columns/hip-hop/8504409/old-town-road-producer-youngkio-interview-lil-nas-x",
         "https://www.yahoo.com/lifestyle/youngkio-dutch-producer-lil-nas-161222997.html",
         "https://www.goodmorningamerica.com/culture/story/lil-nas-bought-town-road-beat-30-story-64511949",
         "https://www.rollingstone.com/music/music-features/lil-nas-x-old-town-road-country-trap-interview-815846/",
         "https://stereogum.com/2288737/shaboozey-ties-lil-nas-x-for-longest-running-1-hit-of-all-time/news"],
caption="Old Town Road cost $50 to make, then spent 19 weeks at number one. Country, rap, or both?",
hashtags=["oldtownroad", "lilnasx", "billyraycyrus", "youngkio", "behindthesong", "songstory", "songbreakdown", "musicfacts"])
