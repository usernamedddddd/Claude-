from studio.film.dsl import film

film('town_same_dream_2',["You","Mia","Ben","Doctor","Nora"],[
("Something followed you out of the dream. And only Mia can see it.",["followed"],["boom"],[
 "hall|You:marked,idle,scared;^Nora:shadow,idle|medium,push_in,You|horror_dark","street|Mia:after,recoil,scared|medium,crash_zoom,Mia|golden_hour"]),
("You turn around. Nothing. Just the street. But Mia keeps backing away.",["Nothing"],["impact"],[
 "street|You:marked,look_around,shocked|medium,push_in,You|golden_hour","street|Mia:after,walk,scared|medium,track,Mia|golden_hour"]),
("That night, for the first time in your life, you are scared to fall asleep.",["scared"],["riser"],[
 "bed|You:pj,idle,scared|wide,push_in,You|night_blue","bed|You:pj,idle,scared|close,push_in,You|night_blue"]),
("So you stay awake. And at three in the morning, a door opens. Just a little.",["door"],["ding"],[
 "bed|You:pj,look_around,scared|medium,push_in,You|night_blue","hall|Nora:shadow,idle|medium,push_in,Nora|horror_dark|fog"]),
("The next night, it opens a little more. You know this part. The whole town told you.",["more"],["riser"],[
 "hall||medium,dolly|portal_glow|portal","street|Ben:worn,talk,scared,You;You:worn,idle,scared,Ben|medium,push_in,Ben|golden_hour","bed|You:worn,idle,shocked|close,push_in,You|night_blue"]),
("You ask Mia what it looks like. She says, it looks tired. Like it has been waiting.",["tired"],["pop"],[
 "apt|You:worn,talk,scared,Mia;Mia:worn,idle,sad,You|medium,push_in,You|warm_interior","apt|Mia:worn,talk,sad|close,push_in,Mia|warm_interior","hall|Nora:shadow,idle,sad|medium,push_in,Nora|night_blue"]),
("And then you get it. You walked everyone home. Everyone you knew.",["knew"],["impact"],[
 "apt|You:worn,idle,shocked|close,crash_zoom,You|warm_interior","town|You:guide,walk,happy;Mia:pj,walk,sleeping|medium,track,You|night_blue|light_pillars"]),
("But there was one more person in that hallway. And you closed the door on them.",["one"],["boom"],[
 "hall|Nora:fading,idle,sad|medium,push_in,Nora|night_blue|fog","hall|You:dream,idle,sad|close,push_in,You|night_blue"]),
("So you do the one thing nobody in this town would do. You go back in. On purpose.",["back"],["riser"],[
 "bed|You:pj,idle,neutral|medium,push_in,You|night_blue","bed|You:pj,sleep,sleeping|wide,push_in,You|night_blue","hall|You:guide,walk,neutral|medium,track,You|portal_glow|fog"]),
("The hallway is empty now. Except for one shape, standing in the dark.",["Except"],["boom"],[
 "hall||medium,dolly|night_blue","hall|Nora:fading,idle,sad|medium,push_in,Nora|night_blue"]),
("You hold out your hand. And you say, sorry. I counted wrong.",["sorry"],["ding"],[
 "hall|You:guide,point,sad,Nora;Nora:fading,idle,sad,You|medium,push_in,You|portal_glow|portal","hall|Nora,idle,happy|close,push_in,Nora|portal_glow"]),
("In the morning, the town has a new neighbor. Nobody remembers her moving in.",["new"],["pop"],[
 "street|Nora,idle,happy|medium,push_in,Nora|golden_hour","street|Ben:after,talk,neutral,Mia;Mia:after,idle,neutral,Ben|medium,push_in,Ben|golden_hour"]),
("She waves at you. And that night, you finally have a dream of your own. Would you have gone back?",["own"],["whoosh"],[
 "street|Nora,talk,happy,You;You,idle,happy,Nora|medium,push_in,Nora|golden_hour","bed|You:pj,sleep,sleeping|medium,push_in,You|warm_interior","street|You,idle,happy;Nora,idle,happy|medium,pull_out,You|golden_hour"]),
],title="In This Town, Everybody Has the Same Dream",series_id="same_dream",part=2,parts=2,hook="Something followed you out of the dream.",music_mood="mysterious",
sets=dict(town='town_night',bed='bedroom',apt='apartment',street='street',hall='corridor',lab='lab'),
caption="Something followed you out of the dream. Would you have gone back? Part 2 (fictional story)",hashtags=["inthistown","fiction","animation","storytime","part2"])
