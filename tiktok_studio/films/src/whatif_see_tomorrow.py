from studio.film.dsl import film

film('whatif_see_tomorrow',["You","Sam"],[
("What if you could see one day ahead? Every morning, you wake up already knowing how today ends.",["ahead"],["whoosh"],[
 "bed|You:pj,sleep,sleeping|wide,push_in,You|night_blue","bed|You:power,power,glowing|close,crash_zoom,You|portal_glow|portal","bed|You:pj,idle,shocked|medium,push_in,You|warm_interior"]),
("At first, it is easy. You never miss a bus. You ace every test. You always know exactly what to say.",["easy"],["pop"],[
 "street|You:sharp,walk,happy|wide,track,You|golden_hour","apt|You:sharp,type,happy|medium,push_in,You|warm_interior","apt|You:sharp,idle,happy|close,push_in,You|warm_interior"]),
("You catch a falling cup before it even slips. Your friend Sam stops laughing.",["before"],["ding"],[
 "apt|You:sharp,point,happy;Sam,idle,happy,You|medium,push_in,You|warm_interior","apt|Sam,recoil,shocked|close,push_in,Sam|warm_interior"]),
("Then come the small problems. You already know every joke. Every gift. Every ending of every movie.",["already"],["impact"],[
 "apt|Sam:cap,talk,happy,You;You:sharp,idle,neutral,Sam|medium,push_in,Sam|warm_interior","apt|You:sharp,idle,sad|close,push_in,You|warm_interior","bed|You:sharp,idle,sad|wide,pull_out,You|night_blue"]),
("Nothing surprises you anymore. You are living every day twice, and enjoying it zero times.",["twice"],["boom"],[
 "street|You:worn,walk,sad|wide,track,You|golden_hour","town|You:worn,idle,sad|wide,orbit,You|night_blue"]),
("Then one night, you look ahead and see Sam step off the curb. A car does not stop.",["Sam"],["riser"],[
 "bed|You:power,power,glowing|medium,push_in,You|night_blue|portal","road|Sam:cap,walk,happy|wide,track,Sam|night_blue","bed|You:pj,recoil,shocked|close,shake,You|night_blue"]),
("So you run. You get there first. You grab his arm, and the car flies past.",["run"],["whoosh"],[
 "street|You,run,scared|wide,track,You|golden_hour","road|You,point,shocked,Sam;Sam:cap,recoil,shocked|medium,crash_zoom,You|golden_hour|shake"]),
("You saved him. But the next morning, you look ahead, and there is nothing there.",["nothing"],["impact"],[
 "street|Sam:cap,idle,happy,You;You,idle,happy,Sam|medium,push_in,Sam|golden_hour","bed|You,power,neutral|medium,push_in,You|warm_interior","sky|You,look_around,scared|wide,pull_out,You|horror_dark|fog"]),
("You changed tomorrow, so it cannot show itself to you anymore.",["changed"],["ding"],[
 "sky|You:worn,idle,shocked|close,push_in,You|night_blue","bed|You:worn,idle,sad|wide,push_in,You|warm_interior"]),
("So you walk outside with no idea what happens next. You take a wrong turn. You are late, and lost.",["lost"],["boom"],[
 "street|You:worn,walk,shocked|wide,track,You|night_blue|fog","street|You:worn,look_around,scared|medium,push_in,You|night_blue|fog","street|You:worn,recoil,shocked|close,shake,You|night_blue"]),
("Then Sam tells a joke. A terrible one. And you laugh so hard you cannot breathe.",["laugh"],["pop"],[
 "street|Sam:after,talk,happy,You;You:free,idle,neutral,Sam|medium,push_in,Sam|golden_hour","street|You:free,recoil,happy;Sam:after,idle,happy,You|wide,push_in,You|golden_hour"]),
("Because you did not see it coming. So, would you want to know how tomorrow ends?",["tomorrow"],["riser"],[
 "town|You:free,idle,happy;Sam:after,idle,happy|wide,orbit,You|night_blue|light_pillars","town|You:free,idle,neutral|close,push_in,You|night_blue"]),
],style="cartoon",title="What If You Could See One Day Ahead?",hook="What If You Could See One Day Ahead?",music_mood="epic",
sets=dict(bed='bedroom',apt='apartment',street='street',road='street+car',town='town_night',sky='plain'),
caption="You always know how today ends. Would you want to? (fictional story)",hashtags=["whatif","superpowers","fiction","animation","storytime"])
