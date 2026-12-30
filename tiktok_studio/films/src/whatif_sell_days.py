from studio.film.dsl import film

film("whatif_sell_days", ["You", "Other", "Ben", "Mia", "Nora", "Doctor"], [
("What if you could sell your worst days?", ["sell"], ["boom"], [
 "lab|Doctor,talk,neutral,You;You,idle,shocked,Doctor|medium,push_in,Doctor|lab_white"]),
("You sign one page. You close your eyes on Monday, and open them on Wednesday.", ["Wednesday"], ["whoosh"], [
 "lab|[paper] THE DAY SHOP / I sell: TUESDAY / They pay: $200 / !SOLD", "bed|You:pj,sleep,sleeping|wide,push_in,You|night_blue", "bed|You:pj,look_around,shocked|medium,push_in,You|warm_interior"]),
("Tuesday was your math final. You do not remember one second of it.", ["math"], [], [
 "street|You,look_around,neutral|wide,push_in,You|golden_hour", "street|You,idle,shocked|close,push_in,You|golden_hour"]),
("Ben: You got a ninety six! How did you do that?", ["ninety", "six"], ["ding"], [
 "street|Ben,talk,happy,You;You,idle,shocked,Ben|medium,push_in,Ben|golden_hour"]),
("You: Honestly? I have no idea.", ["Honestly"], ["pop"], [
 "street|You,talk,happy,Ben;Ben,idle,happy,You|medium,push_in,You|golden_hour"]),
("So you sell another one. The dentist. Moving day. The breakup.", ["another"], ["impact"], [
 "lab|You:sharp,talk,happy,Doctor;Doctor,idle,neutral,You|medium,push_in,You|lab_white", "lab|[paper] SOLD DAYS / 2. The dentist / 3. Moving day / 4. The breakup / !SOLD"]),
("Every bad day, gone. Your whole life is just the good parts now.", ["good"], ["whoosh"], [
 "town|Mia,idle,happy;You:sharp,talk,happy;Ben:after,idle,happy|wide,orbit,You|night_blue|light_pillars", "street|You:sharp,walk,happy|wide,track,You|golden_hour"]),
("Then your grandmother gets sick. The hospital says to come on Thursday.", ["grandmother"], ["silence"], [
 "apt|[phone] CITY HOSPITAL / Nora is asking for you. / Please come Thursday.", "apt|You:sharp,idle,scared|close,push_in,You|warm_interior"]),
("Doctor: Thursday? Oh, that kind pays double.", ["double"], ["riser"], [
 "lab|Doctor,talk,happy,You;You:sharp,idle,sad,Doctor|medium,push_in,Doctor|lab_white"]),
("You sell it. And on Friday morning, your phone rings.", ["Friday"], ["ding"], [
 "lab|[paper] THE DAY SHOP / I sell: THURSDAY / They pay: $400 / !SOLD", "apt|You:sharp,look_around,scared|medium,push_in,You|warm_interior"]),
("Nora: I am home, sweetheart. Thank you for staying. You held my hand for nine hours.", ["nine", "hours"], [], [
 "nora|Nora:pj,talk,happy|medium,push_in,Nora|warm_interior", "nora|Nora:pj,talk,happy|close,push_in,Nora|warm_interior", "apt|You:sharp,idle,shocked|close,push_in,You|warm_interior"]),
("You look at your hand. You were not there.", ["not"], ["boom"], [
 "apt|You:sharp,idle,sad|medium,push_in,You|night_blue"]),
("Somebody was.", ["Somebody"], ["silence"], [
 "ward|Nora:pj,idle,happy,Other;Other,idle,sad,Nora|medium,push_in,Other|night_blue"]),
("You: When I sell a day, who lives it?", ["who"], ["riser"], [
 "lab|You,point,angry,Doctor;Doctor,idle,neutral,You|medium,push_in,You|lab_white"]),
("Doctor: It is on page four. Nobody ever reads page four.", ["four"], ["impact"], [
 "lab|Doctor,talk,neutral|close,push_in,Doctor|lab_white", "lab|[paper] PAGE 4 / Every day must be / lived by somebody."]),
("So you start asking around.", ["asking"], ["whoosh"], [
 "street|You,walk,neutral|wide,track,You|golden_hour"]),
("Ben: After the breakup, you came to my place. We talked until sunrise. Best friend I ever had.", ["sunrise"], [], [
 "street|Ben,talk,happy,You;You,idle,shocked,Ben|medium,push_in,Ben|golden_hour", "town|Ben:pj,talk,sad,Other;Other,idle,sad,Ben|wide,push_in,Other|night_blue", "street|Ben,talk,happy|close,push_in,Ben|golden_hour"]),
("Mia: You finally said sorry to me. In person. That is why I forgave you.", ["sorry"], [], [
 "street|Mia,talk,happy,You;You,idle,sad,Mia|medium,push_in,Mia|golden_hour", "street|You,idle,shocked|close,push_in,You|golden_hour"]),
("You never said sorry. You never talked until sunrise in your life.", ["never"], ["impact"], [
 "town|You:worn,walk,sad|wide,track,You|night_blue", "town|You:worn,idle,sad|close,push_in,You|night_blue"]),
("Everybody you love, loves the one who came on the bad days.", ["bad"], ["boom"], [
 "town|Ben,idle,happy,Other;Other,idle,neutral;Mia,idle,happy,Other|wide,push_in,Other|portal_glow|fog", "town|Other,idle,sad|close,push_in,Other|portal_glow"]),
("That night, somebody knocks on your door.", ["knocks"], ["impact"], [
 "apt|You:worn,look_around,scared|medium,push_in,You|night_blue"]),
("He has your face. He has your voice. But his scarf is black.", ["black"], ["riser"], [
 "hall|Other,idle,neutral|wide,push_in,Other|horror_dark", "hall|Other,idle,neutral|close,push_in,Other|horror_dark"]),
("Other: Hi. I am every day you threw away.", ["threw", "away"], ["boom"], [
 "apt|Other,talk,neutral,You;You:worn,recoil,shocked,Other|medium,push_in,Other|night_blue"]),
("You: What do you want?", ["want"], [], [
 "apt|You:worn,talk,scared|close,push_in,You|night_blue"]),
("Other: I have lived forty one days. Exams. Hospitals. Goodbyes.", ["forty", "one"], [], [
 "apt|Other,talk,sad,You;You:worn,idle,sad,Other|medium,push_in,Other|night_blue", "ward|Other,idle,sad|wide,push_in,Other|horror_dark"]),
("Other: I have never had a birthday.", ["birthday"], ["silence"], [
 "apt|Other,talk,sad|close,push_in,Other|night_blue"]),
("You look at the calendar. Yours is tomorrow.", ["tomorrow"], ["ding"], [
 "apt|[screen] JANUARY 14 / TOMORROW: / My birthday!"]),
("You: Then take it. No money. This one is a gift.", ["gift"], [], [
 "apt|You:worn,talk,happy,Other;Other,idle,shocked,You|medium,push_in,You|warm_interior"]),
("For the first time, he smiles. And you close your eyes.", ["smiles"], ["whoosh"], [
 "apt|Other,idle,happy|close,push_in,Other|warm_interior", "apt|You:worn,idle,sleeping|close,push_in,You|portal_glow"]),
("You open them. Your room is a different color. And the calendar says June.", ["June"], ["impact"], [
 "bed2|You:marked,look_around,shocked|wide,push_in,You|warm_interior", "bed2|[screen] JUNE 20 / Dinner with Ben and Mia"]),
("You: Ben! What happened? Where did five months go?", ["five", "months"], ["whoosh"], [
 "street|You:marked,run,scared|wide,track,You|golden_hour", "street|You:marked,talk,scared,Ben;Ben:after,idle,neutral,You|medium,push_in,You|golden_hour"]),
("Ben: Sorry. Do I know you?", ["know"], ["silence"], [
 "street|Ben:after,talk,neutral|close,push_in,Ben|golden_hour"]),
("Behind him stands you. His scarf is red now. And yours is black.", ["red"], ["riser"], [
 "street|Ben:after,idle,neutral,You;Other:swapped,idle,happy;You:marked,recoil,shocked,Other|wide,push_in,Other|golden_hour", "street|You:marked,idle,shocked|close,crash_zoom,You|horror_dark"]),
("Other: You read page four. You should have read page five.", ["five"], ["boom"], [
 "street|Other:swapped,talk,happy|close,push_in,Other|golden_hour", "lab|[paper] PAGE 5 / A day you SELL comes back. / A day you GIVE does not."]),
("So, would you fight him for your life? Or did he earn it?", ["earn"], ["riser"], [
 "town|You:marked,idle,angry,Other;Other:swapped,idle,neutral,You|wide,push_in,You|portal_glow", "town|You:marked,idle,angry|close,push_in,You|night_blue"]),
], style="drama", title="What If You Could Sell Your Worst Days?", hook="What if you could sell your worst days?", music_mood="mysterious",
series_id="whatif_sell_days", part=1, parts=2,
voices=dict(You="am_puck", Other="am_puck", Ben="am_fenrir", Mia="af_bella", Nora="bf_emma", Doctor="af_nova"),
sets=dict(lab="lab", bed="bedroom", bed2="bedroom#c98fb0", nora="bedroom#d9b98a", ward="corridor#9fc4c9", hall="corridor", apt="apartment", street="street", town="town_night"),
caption="Somebody has to live the days you sell. Did he earn your life? Part 1 (fictional story)",
hashtags=["whatif", "fiction", "animation", "storytime", "part1"])
