from studio.film.dsl import YOU, film

MIA=dict(name="Mia",skin="#E8B48C",shirt="#D94F70",pants="#2B3A55",shoes="#3B2A20",hair="#3A1E14",hair_style="long")
BEN=dict(name="Ben",skin="#8D5A3B",shirt="#E0A030",pants="#4A3A2A",shoes="#222222",hair="#111111",hair_style="short")
NORA=dict(name="Nora",skin="#F0C9A8",shirt="#7B5EA7",pants="#3A3A4A",shoes="#222222",hair="#D8D8D8",hair_style="bun")
film('town_same_dream_2',[
("Something followed you out of the dream. And only Mia can see it.",["followed"],["boom"],[
 "hall|You,idle,scared|medium,push_in,You|horror_dark||thing","street|Mia,recoil,scared|close,crash_zoom,Mia|golden_hour"]),
("You turn around. Nothing. Just the street. But Mia keeps backing away.",["Nothing"],["impact"],[
 "street|You,look_around,shocked|medium,push_in,You|golden_hour","street|Mia,walk,scared|medium,track,Mia|golden_hour"]),
("That night, for the first time in your life, you are scared to fall asleep.",["scared"],["riser"],[
 "bed|You,idle,scared|wide,push_in,You|night_blue","bed|You,idle,scared|close,push_in,You|night_blue"]),
("So you stay awake. And at three in the morning, a door opens. Just a little.",["door"],["ding"],[
 "bed|You,look_around,scared|medium,push_in,You|night_blue","hall||medium,push_in|horror_dark|fog"]),
("The next night, it opens a little more. You know this part. The whole town told you.",["more"],["riser"],[
 "hall||medium,dolly|portal_glow|portal","street|Ben,talk,scared,You;You,idle,scared,Ben|medium,push_in,Ben|golden_hour","bed|You,idle,shocked|close,push_in,You|night_blue"]),
("You ask Mia what it looks like. She says, it looks tired. Like it has been waiting.",["tired"],["pop"],[
 "apt|You,talk,scared,Mia;Mia,idle,sad,You|medium,push_in,You|warm_interior","apt|Mia,talk,sad|close,push_in,Mia|warm_interior","hall||medium,push_in|horror_dark||thing"]),
("And then you get it. You walked everyone home. Everyone you knew.",["knew"],["impact"],[
 "apt|You,idle,shocked|close,crash_zoom,You|warm_interior","town|You,walk,happy;Mia,walk,sleeping|medium,track,You|night_blue|light_pillars"]),
("But there was one more person in that hallway. And you closed the door on them.",["one"],["boom"],[
 "hall||medium,push_in|night_blue|fog|thing","hall|You,idle,sad|close,push_in,You|night_blue"]),
("So you do the one thing nobody in this town would do. You go back in. On purpose.",["back"],["riser"],[
 "bed|You,idle,neutral|medium,push_in,You|night_blue","bed|You,sleep,sleeping|wide,push_in,You|night_blue","hall|You,walk,neutral|medium,track,You|portal_glow|fog"]),
("The hallway is empty now. Except for one shape, standing in the dark.",["Except"],["boom"],[
 "hall||medium,dolly|night_blue","hall||medium,push_in|horror_dark||thing"]),
("You hold out your hand. And you say, sorry. I counted wrong.",["sorry"],["ding"],[
 "hall|You,point,sad|medium,push_in,You|portal_glow|portal|thing","hall|You,talk,sad|close,push_in,You|portal_glow"]),
("In the morning, the town has a new neighbor. Nobody remembers her moving in.",["new"],["pop"],[
 "street|Nora,idle,happy|medium,push_in,Nora|golden_hour","street|Ben,idle,neutral,Mia;Mia,idle,neutral,Ben|medium,push_in,Ben|golden_hour"]),
("She waves at you. And that night, you finally have a dream of your own. Would you have gone back?",["own"],["whoosh"],[
 "street|Nora,talk,happy,You;You,idle,happy,Nora|medium,push_in,Nora|golden_hour","bed|You,sleep,sleeping|medium,push_in,You|warm_interior","street|You,idle,happy;Nora,idle,happy|wide,pull_out,You|golden_hour"]),
],title="In This Town, Everybody Has the Same Dream",series_id="same_dream",part=2,parts=2,hook="Something followed you out of the dream.",music_mood="mysterious",
cast=[YOU,MIA,BEN,NORA],sets=dict(town='town_night',bed='bedroom',apt='apartment',street='street',hall='corridor',lab='lab'),monsters=[dict(id='thing',kind='shadow',scale=1.0)],
caption="Something followed you out of the dream. Would you have gone back? Part 2 (fictional story)",hashtags=["inthistown","fiction","animation","storytime","part2"])
