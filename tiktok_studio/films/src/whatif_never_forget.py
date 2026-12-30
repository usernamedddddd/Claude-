from studio.film.dsl import film

film('whatif_never_forget',["You","Ben","Doctor"],[
("What if you could never forget anything? Not one word. Not one minute. Starting today.",["never"],["whoosh"],[
 "bed|You:pj,sleep,sleeping|wide,push_in,You|night_blue","bed|You:power,power,glowing|close,crash_zoom,You|portal_glow","bed|You:pj,look_around,shocked|medium,push_in,You|warm_interior"]),
("At first, it is perfect. You read a book once, and you own it. You ace every test.",["perfect"],["pop"],[
 "apt|You:sharp,type,happy|medium,push_in,You|warm_interior","street|You:sharp,walk,happy|wide,track,You|golden_hour"]),
("Your friend Ben picks a random Tuesday. You tell him what he said, word for word.",["Tuesday"],["ding"],[
 "street|Ben,talk,happy,You;You:sharp,idle,happy,Ben|medium,push_in,Ben|golden_hour","street|You:sharp,point,happy,Ben;Ben,recoil,shocked,You|medium,push_in,You|golden_hour"]),
("But the bad days stay too. Every mean word. Every time you tripped in front of everyone.",["bad"],["impact"],[
 "bed|You:pj,idle,sad|medium,push_in,You|night_blue","street|You,fall,shocked|wide,push_in,You|golden_hour","bed|You:pj,recoil,scared|close,shake,You|night_blue"]),
("Then you and Ben have a fight. The next day, he says sorry. By Friday, he has forgotten it.",["fight"],["boom"],[
 "apt|Ben,talk,angry,You;You,talk,angry,Ben|medium,push_in,Ben|warm_interior","apt|Ben:worn,talk,sad,You;You,idle,sad,Ben|medium,push_in,Ben|warm_interior","street|Ben:after,walk,happy|wide,track,Ben|golden_hour"]),
("You have not. For you, it is still happening. Every night.",["still"],["riser"],[
 "bed|You:worn,idle,angry|medium,push_in,You|night_blue","bed|You:worn,recoil,sad|close,push_in,You|horror_dark"]),
("Here is the rule nobody told you. Forgetting is how people forgive.",["forgive"],["ding"],[
 "sky|You:worn,idle,shocked|wide,pull_out,You|night_blue|fog","sky|You:worn,idle,sad|close,push_in,You|night_blue"]),
("So you bring it up again. And again. Until Ben stops waiting for you.",["again"],["impact"],[
 "street|You:worn,point,angry,Ben;Ben:after,idle,sad,You|medium,push_in,You|golden_hour","street|Ben:after,walk,sad|wide,track,Ben|night_blue"]),
("A doctor can switch it off. But she cannot choose what fades. Even the day you met Ben could blur.",["choose"],["riser"],[
 "lab|Doctor,talk,neutral,You;You:worn,idle,scared,Doctor|medium,push_in,Doctor|lab_white","lab|You:worn,idle,shocked|close,push_in,You|lab_white","street|Ben,talk,happy,You;You,idle,happy,Ben|wide,pull_out,Ben|portal_glow|fog"]),
("You could keep every perfect minute. Or you could keep your friend. You close your eyes.",["friend"],["silence"],[
 "lab|You:worn,look_around,sad|medium,push_in,You|lab_white","lab|You:worn,idle,sleeping|close,push_in,You|portal_glow"]),
("The next day, you find Ben. You say, I am sorry about our fight.",["sorry"],["whoosh"],[
 "street|You,walk,neutral|wide,track,You|golden_hour","street|You,talk,sad,Ben;Ben:after,idle,neutral,You|medium,push_in,You|golden_hour"]),
("He says, which one? You think about it. You honestly have no idea.",["which"],["pop"],[
 "street|Ben:after,talk,happy,You;You,idle,shocked,Ben|medium,push_in,Ben|golden_hour","street|You,idle,happy|close,push_in,You|golden_hour"]),
("So, would you remember everything? Or is there one day you would let go?",["everything"],["riser"],[
 "town|You,walk,happy;Ben:after,walk,happy|wide,track,You|night_blue|light_pillars","town|You,idle,neutral|close,push_in,You|night_blue"]),
],style="cartoon",title="What If You Could Never Forget?",hook="What If You Could Never Forget?",music_mood="epic",
sets=dict(bed='bedroom',apt='apartment',street='street',lab='lab',town='town_night',sky='plain'),
caption="Every good day stays. So does every bad one. Which day would you let go? (fictional story)",hashtags=["whatif","superpowers","fiction","animation","storytime"])
