from studio.film.dsl import film

film('town_same_dream',["You","Mia","Ben","Doctor","Nora"],[
("In this town, everybody has the same dream. Every night. The exact same one.",["same"],["boom"],[
 "town||aerial,push_in|night_blue|light_pillars","bed|Ben:pj,sleep,sleeping|medium,push_in,Ben|night_blue","bed|Mia:pj,sleep,sleeping|medium,push_in,Mia|night_blue"]),
("At breakfast, nobody asks how you slept. They just argue about the ending.",["ending"],["pop"],[
 "apt|Mia:pj,talk,happy,Ben;Ben:pj,idle,neutral,Mia|medium,push_in,Mia|warm_interior","apt|Ben:pj,point,angry,Mia;Mia:pj,talk,angry,Ben|medium,pull_out,Ben|warm_interior"]),
("Except you. You dream about nothing. Just black, and quiet, until morning.",["Except"],["impact"],[
 "bed|You,idle,neutral|medium,crash_zoom,You|warm_interior","bed|You:pj,sleep,sleeping|wide,push_in,You|night_blue","bed|You:pj,sleep,sleeping|medium,push_in,You|night_blue"]),
("So Mia tells you the dream. There is a long hallway. At the end, a door. And every night, it opens a little more.",["door"],["riser"],[
 "street|Mia,talk,neutral,You;You,idle,neutral,Mia|medium,push_in,Mia|golden_hour","hall||medium,dolly|night_blue","hall|Mia:pj,walk,scared|medium,track,Mia|night_blue|fog","hall|Mia:pj,idle,scared|close,push_in,Mia|portal_glow"]),
("You ask what is behind it. She stops smiling. Nobody knows. They always wake up first.",["behind"],["ding"],[
 "street|You,talk,neutral,Mia;Mia,idle,sad,You|medium,push_in,You|golden_hour","street|Mia,idle,scared|close,push_in,Mia|golden_hour"]),
("Then one morning, the whole town wakes up screaming. Last night, the door was wide open.",["screaming"],["boom"],[
 "bed|Ben:pj,recoil,shocked|medium,shake,Ben|warm_interior|shake","street|Mia:pj,run,scared;Ben:pj,run,shocked|wide,track,Mia|golden_hour","hall||medium,push_in|portal_glow|portal"]),
("And the person standing behind it was you.",["you"],["impact"],[
 "hall|You:dream,idle,neutral|medium,push_in,You|portal_glow|portal","hall|You:dream,idle,glowing|close,crash_zoom,You|portal_glow"]),
("Now people cross the street when you walk by. So the doctor asks you to do one thing. Sleep.",["Sleep"],["whoosh"],[
 "street|You:worn,walk,sad;Ben:worn,recoil,scared,You|medium,track,You|golden_hour","lab|Doctor,talk,neutral,You;You:worn,idle,scared,Doctor|medium,push_in,Doctor|lab_white","lab|You:worn,idle,scared|close,push_in,You|lab_white"]),
("You close your eyes. And for the first time, it is not black. You see the hallway. From the other side.",["other"],["riser"],[
 "lab|You:worn,idle,sleeping|close,push_in,You|night_blue","hall|You:dream,look_around,shocked|medium,pull_out,You|portal_glow|fog","hall|You:dream,idle,shocked|close,push_in,You|portal_glow"]),
("The whole town is in there, sleepwalking. They were never dreaming. They were lost.",["lost"],["boom"],[
 "hall|Mia:pj,idle,sleeping;Ben:pj,idle,sleeping|medium,push_in,Mia|night_blue|fog","hall|Doctor:pj,walk,sleeping|medium,track,Doctor|night_blue|fog","hall|Mia:pj,idle,sleeping|close,push_in,Mia|night_blue"]),
("So you hold the door open. And one by one, you walk them home.",["home"],["ding"],[
 "hall|You:guide,point,happy,Mia;Mia:pj,idle,sleeping|medium,push_in,You|portal_glow|portal","town|You:guide,walk,happy;Mia:pj,walk,sleeping;Ben:pj,walk,sleeping|wide,track,You|night_blue|light_pillars"]),
("The next morning, nobody remembers a dream. They just smile, and say good morning.",["nobody"],["pop"],[
 "street|Ben:after,talk,happy,You;You:guide,idle,happy,Ben|medium,push_in,Ben|golden_hour","street|You:guide,idle,happy|medium,push_in,You|golden_hour"]),
("Except Mia. She leans in and whispers. Who was that standing behind you?",["behind"],["boom"],[
 "street|Mia:after,talk,scared,You;You:marked,idle,happy,Mia|medium,push_in,Mia|golden_hour","street|You:marked,idle,shocked|extreme_close,push_in,You|golden_hour","hall|You:marked,idle,scared;^Nora:shadow,idle|medium,push_in,You|horror_dark"]),
],title="In This Town, Everybody Has the Same Dream",series_id="same_dream",part=1,parts=2,hook="In this town, everybody has the same dream.",music_mood="mysterious",
sets=dict(town='town_night',bed='bedroom',apt='apartment',street='street',hall='corridor',lab='lab'),
caption="Everybody in this town has the same dream. Except you. Would you open the door? Part 1 (fictional story)",hashtags=["inthistown","fiction","animation","storytime","dreams"])
