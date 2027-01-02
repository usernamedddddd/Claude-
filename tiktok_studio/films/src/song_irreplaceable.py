"""Song breakdown: Irreplaceable by Beyoncé. Facts checked Jan 2 2027 against the pages in `sources`; each has two.
Left out because sources disagree or only one has it: who it was first meant for besides Ne-Yo (said here as his own claim),
the credit dispute, the higher key. No lyrics are quoted."""
from studio.film.dsl import film

STAR = dict(name="Star", skin="#B57B52", hair="#8A5A2C", hair_style="swoop", outfit="#E0A526", shirt="#E0A526", accent="#FFF1C9", outfit_type="dress")
WRITER = dict(name="Writer", skin="#8A5A3C", hair="#17110E", hair_style="short", outfit="#2C7FB8", shirt="#2C7FB8", accent="#F4E3C1", outfit_type="jacket",
              pants="#23263A", shoes="#F4F0E6", accessory="cap", long_sleeves=True)
AUNT = dict(name="Aunt", skin="#8F5E40", hair="#2A1712", hair_style="bun", outfit="#C8324F", shirt="#C8324F", accent="#F2C14E", outfit_type="dress")
PRODUCER = dict(name="Producer", skin="#9A623F", hair="#1A1210", hair_style="bald", face="beard", outfit="#F2703B", shirt="#F2703B", accent="#2B2F42", outfit_type="hoodie",
                pants="#2C4A6E", shoes="#EDE8DE", accessory="headphones", long_sleeves=True)
LOOKS = {"Star": {"home": dict(outfit="#7FA8C9", shirt="#7FA8C9", hair_style="bun"),
                  "club": dict(outfit="#B0267A", shirt="#B0267A", accent="#F4EFFF", wear=["glasses"]),
                  "country": dict(outfit="#B5482F", shirt="#B5482F", accent="#F4E3C1", accessory="cowboy_hat")},
         "Writer": {"country": dict(outfit="#8A5A34", shirt="#8A5A34", accent="#E8C98A", accessory="cowboy_hat"),
                    "bare": dict(outfit="#4B4F6B", shirt="#4B4F6B", outfit_type="hoodie", accessory="none")}}

film("song_irreplaceable", [STAR, WRITER, AUNT, PRODUCER], [
("The man behind this Beyoncé anthem says he wrote it for himself.", ["man", "himself"], ["boom"], [
 "stage|Star,sing,happy|low_angle,crash_zoom,Star|portal_glow|sparks", "vinyl|Writer,point,smug|medium,push_in,Writer|golden_hour|dust"]),
("It's Irreplaceable, by Beyoncé, from 2006.", ["Irreplaceable"], ["pop"], [
 "vinyl|Star,hips,smug|medium,orbit,Star|portal_glow|dust", "dream||medium,push_in|portal_glow|dust|tape: BEYONCE / 2006"]),
("It began as a guitar tune. The singer Ne-Yo heard it, and thought of country music.", ["guitar", "country"], ["ding"], [
 "studio|Writer,headphones,neutral|medium,push_in,Writer|warm_interior|dust", "dream||medium,orbit|golden_hour|dust|record: COUNTRY", "vinyl|Writer:country,look_around,happy|medium,push_in,Writer|golden_hour|dust"]),
("He pictured Shania Twain or Faith Hill singing it.", ["Shania", "Faith"], ["pop"], [
 "stage|Writer:country,point,happy|medium,push_in,Writer|golden_hour|dust", "dream||medium,push_in|portal_glow|dust|paper: WHO SINGS? / Shania? / Faith?"]),
("One idea came from his aunt. He says she told a cheating boyfriend where to find his things. In a box.", ["aunt", "box"], ["silence"], [
 "apartment|Aunt,hips,angry|medium,push_in,Aunt|warm_interior", "dream||medium,push_in|night_blue|dust|broken", "apartment|Aunt,point,angry|close,push_in,Aunt|warm_interior"]),
("But there was a problem. From a man, Ne-Yo said, those words sound mean.", ["man", "mean"], ["impact"], [
 "studio|Writer:bare,sing,angry|medium,push_in,Writer|alarm_red|dust", "studio|Writer:bare,cover,sad|close,push_in,Writer|night_blue"]),
("From a woman, they sound powerful.", ["woman", "powerful"], ["boom"], [
 "stage|Star,sing,happy|low_angle,push_in,Star|golden_hour|sparks"]),
("Ne-Yo says maybe six other women turned it down first.", ["six"], ["pop"], [
 "street|Writer:bare,phone,sad|medium,push_in,Writer|night_blue", "dream||medium,push_in|night_blue|dust|big: 6 / NOs"]),
("Even Beyoncé wasn't sure. Her album was made for the club, and this was not.", ["sure", "club"], ["riser"], [
 "penthouse|Star:home,look_around,neutral|medium,push_in,Star|warm_interior", "stage|Star:club,dance,happy|medium,orbit,Star|portal_glow|confetti", "studio|Star:home,headphones,neutral|close,push_in,Star|night_blue|dust"]),
("The producer Swizz Beatz told her to keep it. And she had the drums changed.", ["keep", "drums"], ["ding"], [
 "studio|Producer,talk,happy;^Star:home,idle,neutral|medium,push_in,Producer|warm_interior", "studio|Producer,faders,happy|medium,orbit,Producer|portal_glow|dust", "studio|Star:home,headphones,happy|close,push_in,Star|warm_interior"]),
("That December, it hit number one. And it stayed there for ten weeks.", ["one", "ten"], ["boom"], [
 "stage|Star,celebrate,happy|wide,push_in,Star|golden_hour|confetti", "dream||medium,push_in|portal_glow|confetti|big: 10 / WEEKS"]),
("Billboard named it the top song of 2007.", ["top"], ["ding"], [
 "dream||medium,orbit|golden_hour|confetti|record: NO. 1", "stage|Star,hips,happy|low_angle,push_in,Star|golden_hour|confetti"]),
("And the country idea? In 2007, she sang it with the country duo Sugarland.", ["country", "Sugarland"], ["whoosh"], [
 "vinyl|Star:country,hips,smug|medium,push_in,Star|golden_hour|dust", "stage|Star:country,sing,happy|medium,orbit,Star|golden_hour|sparks"]),
("[take] Same words. New voice. And it became a different song.", ["voice", "different"], ["silence"], [
 "dream||medium,push_in|portal_glow|dust|split", "vinyl|Star,point,smug;^Writer,idle,happy|medium,orbit,Star|portal_glow|dust"]),
("So, would it still work if a man sang it?", ["man"], ["riser"], [
 "stage|Writer,sing,smug|medium,push_in,Writer|portal_glow|sparks"]),
], style="music", song="Irreplaceable", artist="Beyoncé", title="Ne-Yo says he wrote this Beyoncé hit for himself", hook="The man behind this Beyoncé anthem says he wrote it for himself.", music_mood="emotional",
sets=dict(vinyl="vinyl", dream="dream", studio="studio", stage="stage", penthouse="penthouse", street="street", apartment="apartment"), looks=LOOKS,
sources=["https://stereogum.com/2214511/the-number-ones-beyonces-irreplaceable/columns/the-number-ones",
         "https://www.songfacts.com/facts/beyonce/irreplaceable", "https://en.wikipedia.org/wiki/Irreplaceable",
         "https://revolt.tv/article/2023-08-05/320118/neyo-addresses-the-misogynistic-origins-of-irreplaceable",
         "https://www.cheatsheet.com/news/beyonces-hit-track-irreplaceable-was-almost-a-country-song.html",
         "https://www.udiscovermusic.com/news/ne-yo-zach-sang-show/",
         "https://billboard.com/articles/columns/pop/8062902/beyonce-no-1-hot-100-singles-ranked"],
caption="Ne-Yo says he wrote Irreplaceable for himself. Then Beyoncé sang it. Would it still work if a man sang it?",
hashtags=["beyonce", "irreplaceable", "neyo", "bday", "behindthesong", "songstory", "songbreakdown", "rnb", "musicfacts"])
