from studio.film.dsl import YOU, film

MIA=dict(name="Mia",skin="#E8B48C",shirt="#D94F70",pants="#2B3A55",shoes="#3B2A20",hair="#3A1E14",hair_style="long")
DOC=dict(name="Doctor",skin="#F0C9A8",pants="#3A4A66",hair="#5A3A22",hair_style="bun",accessory="lab_coat",body="tall")
BEN=dict(name="Ben",skin="#8D5A3B",shirt="#E0A030",pants="#4A3A2A",shoes="#222222",hair="#111111",hair_style="short")
film('town_same_dream',[
("In this town, everybody has the same dream. Every night. The exact same one.",["same"],["boom"],[
 "town||aerial,push_in|night_blue|light_pillars","bed|Ben,sleep,sleeping|medium,push_in,Ben|night_blue","bed|Mia,sleep,sleeping|close,push_in,Mia|night_blue"]),
("At breakfast, nobody asks how you slept. They just argue about the ending.",["ending"],["pop"],[
 "apt|Mia,talk,happy,Ben;Ben,idle,neutral,Mia|medium,push_in,Mia|warm_interior","apt|Ben,point,angry,Mia;Mia,talk,angry,Ben|wide,pull_out,Ben|warm_interior"]),
("Except you. You dream about nothing. Just black, and quiet, until morning.",["Except"],["impact"],[
 "bed|You,idle,neutral|medium,crash_zoom,You|warm_interior","bed|You,sleep,sleeping|wide,push_in,You|night_blue","bed|You,sleep,sleeping|close,hold,You|night_blue"]),
("So Mia tells you the dream. There is a long hallway. At the end, a door. And every night, it opens a little more.",["door"],["riser"],[
 "street|Mia,talk,neutral,You;You,idle,neutral,Mia|medium,push_in,Mia|golden_hour","hall||medium,dolly|night_blue","hall|Mia,walk,scared|medium,track,Mia|night_blue|fog","hall|Mia,idle,scared|close,push_in,Mia|portal_glow"]),
("You ask what is behind it. She stops smiling. Nobody knows. They always wake up first.",["behind"],["ding"],[
 "street|You,talk,neutral,Mia;Mia,idle,sad,You|medium,push_in,You|golden_hour","street|Mia,idle,scared|close,push_in,Mia|golden_hour"]),
("Then one morning, the whole town wakes up screaming. Last night, the door was wide open.",["screaming"],["boom"],[
 "bed|Ben,recoil,shocked|medium,shake,Ben|warm_interior|shake","street|Mia,run,scared;Ben,run,shocked|wide,track,Mia|golden_hour","hall||medium,push_in|portal_glow|portal"]),
("And the person standing behind it was you.",["you"],["impact"],[
 "hall|You,idle,neutral|medium,push_in,You|portal_glow|portal","hall|You,idle,glowing|close,crash_zoom,You|portal_glow"]),
("Now people cross the street when you walk by. So the doctor asks you to do one thing. Sleep.",["Sleep"],["whoosh"],[
 "street|You,walk,sad;Ben,recoil,scared,You|wide,track,You|golden_hour","lab|Doctor,talk,neutral,You;You,idle,scared,Doctor|medium,push_in,Doctor|lab_white","lab|You,idle,scared|close,push_in,You|lab_white"]),
("You close your eyes. And for the first time, it is not black. You see the hallway. From the other side.",["other"],["riser"],[
 "lab|You,idle,sleeping|close,push_in,You|night_blue","hall|You,look_around,shocked|medium,pull_out,You|portal_glow|fog","hall|You,idle,shocked|medium,push_in,You|portal_glow"]),
("The whole town is in there, sleepwalking. They were never dreaming. They were lost.",["lost"],["boom"],[
 "hall|Mia,idle,sleeping;Ben,idle,sleeping|medium,push_in,Mia|night_blue|fog","hall|Doctor,walk,sleeping|medium,track,Doctor|night_blue|fog","hall|Mia,idle,sleeping|close,push_in,Mia|night_blue"]),
("So you hold the door open. And one by one, you walk them home.",["home"],["ding"],[
 "hall|You,point,happy,Mia;Mia,idle,sleeping|medium,push_in,You|portal_glow|portal","town|You,walk,happy;Mia,walk,sleeping;Ben,walk,sleeping|wide,track,You|night_blue|light_pillars"]),
("The next morning, nobody remembers a dream. They just smile, and say good morning.",["nobody"],["pop"],[
 "street|Ben,talk,happy,You;You,idle,happy,Ben|wide,push_in,Ben|golden_hour","street|You,idle,happy|medium,push_in,You|golden_hour"]),
("Except Mia. She leans in and whispers. Who was that standing behind you?",["behind"],["boom"],[
 "street|Mia,talk,scared,You;You,idle,happy,Mia|medium,push_in,Mia|golden_hour","street|You,idle,shocked|extreme_close,push_in,You|golden_hour","hall|You,idle,scared|medium,push_in,You|horror_dark||thing"]),
],title="In This Town, Everybody Has the Same Dream",series_id="same_dream",part=1,parts=2,hook="In this town, everybody has the same dream.",music_mood="mysterious",
cast=[YOU,MIA,DOC,BEN],sets=dict(town='town_night',bed='bedroom',apt='apartment',street='street',hall='corridor',lab='lab'),monsters=[dict(id='thing',kind='shadow',scale=1.0)],
caption="Everybody in this town has the same dream. Except you. Would you open the door? Part 1 (fictional story)",hashtags=["inthistown","fiction","animation","storytime","dreams"])
