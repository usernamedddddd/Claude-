from studio.film.dsl import film

film("town_no_secrets", ["You", "Mia", "Ben", "Nora", "Ava"], [
("In this town, nobody is allowed to keep a secret.", ["secret"], ["boom"], [
 "town||aerial,push_in|night_blue|light_pillars", "town|Mia,talk,neutral,Ben;Ben,idle,shocked,Mia|medium,push_in,Mia|night_blue"]),
("Every night at nine, everybody stands in the street and says one out loud.", ["everybody"], ["ding"], [
 "town|Ben,idle,neutral;Nora,idle,neutral;Mia,idle,neutral|wide,push_in|night_blue|light_pillars", "town|Nora,talk,neutral|medium,push_in,Nora|night_blue"]),
("Ben hates Mia's singing. Mia knows, because she reads his mail. They nod, and go home.", ["reads"], ["pop"], [
 "town|Ben,talk,sad,Mia;Mia,idle,neutral,Ben|medium,push_in,Ben|night_blue", "town|Mia,talk,happy,Ben;Ben,idle,shocked,Mia|medium,push_in,Mia|night_blue",
 "town|Ben,walk,neutral;Mia,walk,neutral|wide,track,Ben|night_blue"]),
("Except you. You just moved in. You say you have no secrets. And the whole street goes quiet.", ["Except"], ["impact"], [
 "town|You,idle,neutral|medium,crash_zoom,You|night_blue", "town|You,talk,happy|close,push_in,You|night_blue",
 "town|Mia,idle,scared,You;Ben,recoil,scared,You|medium,push_in,Mia|horror_dark"]),
("By morning, your color is fading. Your clothes. Everything but your red scarf.", ["fading"], ["riser"], [
 "bed|You:faded,look_around,shocked|medium,push_in,You|warm_interior", "bed|You:faded,idle,scared|close,push_in,You|warm_interior"]),
("Old Nora takes one look. Here, a secret eats you from the inside, she says. Keep it too long, and only this is left.", ["inside"], ["whoosh"], [
 "street|Nora,idle,shocked,You;You:faded,idle,scared,Nora|medium,push_in,Nora|golden_hour", "street|Nora,talk,sad|close,push_in,Nora|golden_hour",
 "street|You:faded,idle,scared|close,push_in,You|golden_hour"]),
("She points down the road. A shadow is standing there. In a red scarf.", ["shadow"], ["boom"], [
 "street|Nora,point,scared,You;You:faded,look_around,scared|medium,push_in,Nora|golden_hour", "town|Ava:shadow,idle|medium,push_in,Ava|horror_dark|fog"]),
("So you confess the small ones. You broke Ben's window. You cheat at cards. You only get darker.", ["darker"], ["impact"], [
 "town|You:faded,talk,sad,Ben;Ben,idle,angry,You|medium,push_in,You|night_blue", "town|You:faded,talk,scared|close,push_in,You|night_blue",
 "town|You:gray,look_around,shocked|medium,crash_zoom,You|horror_dark"]),
("Because you know it is not those. It is the big one.", ["big"], ["riser"], [
 "town|You:gray,idle,sad|close,push_in,You|night_blue", "town|Ava:shadow,idle,sad|wide,push_in,Ava|night_blue|fog"]),
("So you say it. I ran away from home. And I never told my sister why.", ["sister"], ["silence"], [
 "town|You:gray,talk,sad;^Mia,idle,sad|medium,push_in,You|night_blue", "town|You:gray,talk,sad|close,push_in,You|night_blue"]),
("Your color comes rushing back. And at the end of the road, the shadow takes a step.", ["back"], ["whoosh"], [
 "town|You,look_around,happy|medium,pull_out,You|portal_glow", "town|Ava:shadow,walk|medium,track,Ava|night_blue|fog"]),
("She says, I have one too. I came here to find you.", ["you"], ["ding"], [
 "town|Ava,talk,sad,You;You,idle,shocked,Ava|medium,push_in,Ava|portal_glow", "town|Ava,idle,happy|close,push_in,Ava|portal_glow"]),
("Everybody goes home happy. Except Mia. She is still standing there. And she is turning gray.", ["gray"], ["boom"], [
 "town|You,walk,happy;Ava,walk,happy|wide,track,You|night_blue|light_pillars", "town|Mia,idle,scared|medium,push_in,Mia|night_blue",
 "town|Mia:gray,idle,scared|close,push_in,Mia|horror_dark"]),
], title="In This Town, Nobody Can Keep a Secret", hook="In this town, nobody is allowed to keep a secret.", music_mood="mysterious",
sets=dict(town="town_night", bed="bedroom", street="street"),
caption="Every night, everybody in this town says a secret out loud. What is Mia hiding? (fictional story)",
hashtags=["inthistown", "fiction", "animation", "storytime"])
