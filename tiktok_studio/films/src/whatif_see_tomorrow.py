from studio.film.dsl import YOU, film

film('whatif_see_tomorrow',[
("What if you could see one day ahead? Every morning, you wake up already knowing how today ends.",["ahead"],["whoosh"],[
 "bed|You,sleep,sleeping|wide,push_in,You|night_blue","bed|You,power,glowing|close,crash_zoom,You|portal_glow|portal","bed|You,idle,shocked|medium,push_in,You|warm_interior"]),
("At first, it is easy. You never miss a bus. You ace every test. You always know exactly what to say.",["easy"],["pop"],[
 "street|You,walk,happy|wide,track,You|golden_hour","apt|You,type,happy|medium,push_in,You|warm_interior","apt|You,idle,happy|close,push_in,You|warm_interior"]),
("You catch a falling cup before it even slips. Your friend Sam stops laughing.",["before"],["ding"],[
 "apt|You,point,happy;Sam,idle,happy,You|medium,push_in,You|warm_interior","apt|Sam,recoil,shocked|close,push_in,Sam|warm_interior"]),
("Then come the small problems. You already know every joke. Every gift. Every ending of every movie.",["already"],["impact"],[
 "apt|Sam,talk,happy,You;You,idle,neutral,Sam|medium,push_in,Sam|warm_interior","apt|You,idle,sad|close,push_in,You|warm_interior","bed|You,idle,sad|wide,pull_out,You|night_blue"]),
("Nothing surprises you anymore. You are living every day twice, and enjoying it zero times.",["twice"],["boom"],[
 "street|You,walk,sad|wide,track,You|golden_hour","town|You,idle,sad|wide,orbit,You|night_blue"]),
("Then one night, you look ahead and see Sam step off the curb. A car does not stop.",["Sam"],["riser"],[
 "bed|You,power,glowing|medium,push_in,You|night_blue|portal","street|Sam,walk,happy|wide,track,Sam|night_blue","bed|You,recoil,shocked|close,shake,You|night_blue"]),
("So you run. You get there first. You grab his arm, and the car flies past.",["run"],["whoosh"],[
 "street|You,run,scared|wide,track,You|golden_hour","street|You,point,shocked,Sam;Sam,recoil,shocked|medium,crash_zoom,You|golden_hour|shake"]),
("You saved him. But the next morning, you look ahead, and there is nothing there.",["nothing"],["impact"],[
 "street|Sam,idle,happy,You;You,idle,happy,Sam|medium,push_in,Sam|golden_hour","bed|You,power,neutral|medium,push_in,You|warm_interior","sky|You,look_around,scared|wide,pull_out,You|horror_dark|fog"]),
("You changed tomorrow, so it cannot show itself to you anymore.",["changed"],["ding"],[
 "sky|You,idle,shocked|close,push_in,You|night_blue","bed|You,idle,sad|wide,push_in,You|warm_interior"]),
("So you walk outside with no idea what happens next. You take a wrong turn. You are late, and lost.",["lost"],["boom"],[
 "street|You,walk,shocked|wide,track,You|night_blue|fog","street|You,recoil,shocked|medium,shake,You|night_blue"]),
("Then Sam tells a joke. A terrible one. And you laugh so hard you cannot breathe.",["laugh"],["pop"],[
 "street|Sam,talk,happy,You;You,idle,neutral,Sam|medium,push_in,Sam|golden_hour","street|You,recoil,happy;Sam,idle,happy,You|wide,push_in,You|golden_hour"]),
("Because you did not see it coming. So, would you want to know how tomorrow ends?",["tomorrow"],["riser"],[
 "town|You,idle,happy;Sam,idle,happy|wide,orbit,You|night_blue|light_pillars","town|You,idle,neutral|close,push_in,You|night_blue"]),
],title="What If You Could See One Day Ahead?",hook="What If You Could See One Day Ahead?",music_mood="epic",
cast=[YOU,dict(name="Sam",skin="#C68E62",shirt="#2F9E6E",pants="#2B3A55",shoes="#3B2A20",hair="#2A1A12",hair_style="curly")],
sets=dict(bed='bedroom',apt='apartment',street='street',town='town_night',sky='plain'),monsters=[],
caption="You always know how today ends. Would you want to? (fictional story)",hashtags=["whatif","superpowers","fiction","animation","storytime"])
