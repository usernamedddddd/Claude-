"""Shot in Roblox Studio (studio/roblox): hard_hat is drawn as a wide hat, a sad face looks at the ground, power waves."""
from studio.film.dsl import CAST, LOOKS, film

HAT = {"accessory": "hard_hat"}
for n in ("Mia", "Ben", "Nora", "Sam"):
    LOOKS[n]["hat"] = HAT
MOONS = [dict(id=i, kind="eyes", color="#EFE6C8", glow="#2E6FD8", scale=s) for i, s in
         (("moon", 1), ("moon_opens", 1), ("moon_awake", 1), ("moon_near", 1.7), ("moon_happy", 1.7))]

film("town_look_up", ["You", "Mia", "Ben", "Nora", "Sam"], [
("In this town, nobody ever looks up. Not once. Not ever.", ["up"], ["boom"], [
 "st|Mia:hat,walk,sad;Ben:hat,walk,sad;^Sam:hat,walk,sad|wide,push_in|night_blue", "st|Ben:hat,walk,sad|medium,track,Ben|night_blue"]),
("They all wear wide hats. They even paint the stars on the road, so nobody has to check.", ["stars"], ["pop"], [
 "st|Mia:hat,idle,sad;Sam:hat,idle,sad|medium,push_in,Mia|night_blue", "st||aerial,push_in|night_blue"]),
("Except you. You moved in yesterday, and nobody told you why.", ["Except"], ["impact"], [
 "st|You,look_around,neutral;^Ben:hat,walk,sad;^Mia:hat,walk,sad|medium,crash_zoom,You|night_blue", "st|You,idle,neutral|close,push_in,You|night_blue"]),
("So you ask Ben. What happens if I look? He pulls his hat down low.", ["look"], ["ding"], [
 "st|You,talk,neutral,Ben;Ben:hat,idle,sad,You|medium,push_in,You|night_blue", "st|Ben:hat,idle,sad|close,push_in,Ben|night_blue"]),
("It looks back.", ["back"], ["boom"], ["st|Ben:hat,talk,scared|extreme_close,crash_zoom,Ben|horror_dark"]),
("You laugh. You walk to the middle of the road. And you look up.", ["up"], ["riser"], [
 "st|You,walk,happy|medium,track,You|night_blue", "st|You,idle,neutral,moon|close,push_in,You|night_blue"]),
("The moon is huge. It is beautiful. And then, very slowly, it opens one eye.", ["eye"], ["silence"], [
 "st||wide,push_in,moon|night_blue||moon", "st||medium,push_in,moon_opens|night_blue||moon_opens"]),
("You run. But every road ends in the same place. And every time, the moon is closer.", ["closer"], ["boom"], [
 "st|You,run,scared|medium,track,You|horror_dark|shake", "st|You,run,scared|wide,push_in,moon_near|horror_dark||moon_near"]),
("Then old Nora grabs your arm. It is not angry, she says. It is lonely. Nobody has looked at it for a hundred years.", ["lonely"], ["whoosh"], [
 "st|Nora:hat,point,sad,You;You,recoil,scared,Nora|medium,push_in,Nora|night_blue", "st|Nora:hat,talk,sad|close,push_in,Nora|night_blue",
 "st||close,push_in,moon_awake|night_blue||moon_awake"]),
("So you stop running. You look up again. And you wave.", ["wave"], ["riser"], [
 "st|You,idle,neutral,moon|close,push_in,You|night_blue", "st|You,power,happy|wide,push_in,moon_near|portal_glow||moon_near"]),
("The moon stops. And for the first time in a hundred years, it smiles.", ["smiles"], ["ding"], [
 "st||medium,hold,moon_near|portal_glow||moon_near", "st||medium,push_in,moon_happy|portal_glow||moon_happy"]),
("One by one, the hats come off. One by one, the whole town looks up.", ["hats"], ["pop"], [
 "st|Ben,idle,happy,moon;Sam,idle,happy,moon;^Nora,idle,happy,moon|medium,pull_out,Ben|portal_glow", "st|Ben,power,happy;Sam,power,happy;You,power,happy|wide,pull_out,moon_happy|portal_glow||moon_happy"]),
("Everybody except Mia. She is still staring at the ground. You waved, she whispers. Now it knows which one is you.", ["you"], ["boom"], [
 "st|Mia:hat,idle,sad|medium,push_in,Mia|night_blue", "st|Mia:hat,talk,scared,You;You,idle,shocked,Mia|medium,push_in,Mia|night_blue",
 "st||extreme_close,crash_zoom,moon_near|horror_dark||moon_near"]),
], title="In This Town, Nobody Ever Looks Up", hook="In this town, nobody ever looks up.", music_mood="mysterious",
sets=dict(st="town_night"), monsters=MOONS,
caption="Nobody in this town ever looks up. Except you. Would you look? (fictional story)",
hashtags=["inthistown", "fiction", "animation", "storytime"])
