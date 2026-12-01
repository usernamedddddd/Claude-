"""Generate data/agents/agents.json from the compact table below.

Ability names and key bindings were cross-checked against community sources on
2026-12-01 (see SOURCES). Descriptions are short summaries written for AIM.AI.
Costs are only filled where a source reported them; everything else is null and
shown as "verify in-game" in the app.
"""
import json
from pathlib import Path

# (key, name, slot, summary)  slot: basic | signature | ultimate | passive
A = {
 "Jett": ("Duelist", [("C","Cloudburst","basic","Throws a short-lived smoke cloud that blocks vision."),("Q","Updraft","basic","Launches Jett upward."),("E","Tailwind","signature","Dash in the movement direction after a brief activation window."),("X","Blade Storm","ultimate","Equips precise throwing knives that refresh on kills.")]),
 "Phoenix": ("Duelist", [("C","Blaze","basic","Creates a wall of fire that blocks vision, damages enemies and heals Phoenix."),("Q","Curveball","basic","Curving flare that blinds players who look at it."),("E","Hot Hands","signature","Fireball that leaves a damaging zone that heals Phoenix."),("X","Run It Back","ultimate","Marks a location; if Phoenix dies or the timer ends he returns there at full health.")]),
 "Raze": ("Duelist", [("C","Boom Bot","basic","Bot that seeks enemies in front of it and explodes."),("Q","Blast Pack","basic","Sticky satchel that damages and can launch Raze."),("E","Paint Shells","signature","Cluster grenade that splits into sub-munitions."),("X","Showstopper","ultimate","Rocket launcher with a large explosion radius.")]),
 "Reyna": ("Duelist", [("C","Leer","basic","Destructible eye that nearsights enemies who look at it."),("Q","Devour","basic","Consumes a soul orb from a kill to heal over time."),("E","Dismiss","signature","Consumes a soul orb to become briefly intangible."),("X","Empress","ultimate","Combat frenzy that boosts fire rate and empowers soul orb abilities.")]),
 "Yoru": ("Duelist", [("C","Fakeout","basic","Sends out a decoy that imitates Yoru."),("Q","Blindside","basic","Flash fragment that bounces off a surface before detonating."),("E","Gatecrash","signature","Places a tether Yoru can teleport to."),("X","Dimensional Drift","ultimate","Enter another dimension, unseen by enemies, to scout and reposition.")]),
 "Neon": ("Duelist", [("C","Fast Lane","basic","Two parallel energy walls that block vision and damage players crossing them."),("Q","Relay Bolt","basic","Bouncing bolt that concusses an area where it lands."),("E","High Gear","signature","Sprint, with a slide available while sprinting."),("X","Overdrive","ultimate","Full speed plus a precise lightning beam weapon.")]),
 "Iso": ("Duelist", [("C","Contingency","basic","Pushes forward a wall that blocks bullets."),("Q","Undercut","basic","Bolt that passes through walls and applies Fragile to enemies hit."),("E","Double Tap","signature","Shield that absorbs one damage instance; refreshed by kill orbs."),("X","Kill Contract","ultimate","Pulls Iso and the first enemy hit into an arena for a 1v1 duel.")]),
 "Waylay": ("Duelist", [("C","Saturate","basic","Throwable that hinders enemies in an area."),("Q","Lightspeed","basic","Dash in a straight line at high speed."),("E","Refract","signature","Marks a spot Waylay can return to after a delay or on reactivation."),("X","Convergent Paths","ultimate","Sends a beam forward that hinders enemies in its path.")]),
 "Hush": ("Duelist", [("C","Flow","basic","Places an anchor that pulls Hush toward it after a delay."),("Q","Flashbulb","basic","Flash that can be redirected toward the crosshair on reactivation."),("E","Displacement","signature","Pulls players to its centre; anyone pulled into a surface or another player is concussed. Refreshes every two kills."),("X","Suspension","ultimate","Steered with the crosshair; lifts every player it catches."),("—","Telekinesis","passive","Pick up weapons and the Spike and use switches from further away.")]),
 "Brimstone": ("Controller", [("C","Stim Beacon","basic","Beacon that gives nearby allies a combat stim."),("Q","Incendiary","basic","Grenade-launched molotov that leaves a damaging fire zone."),("E","Sky Smoke","signature","Calls smokes onto locations chosen on the tactical map."),("X","Orbital Strike","ultimate","Large orbital laser that deals heavy damage over time in a chosen area.")]),
 "Viper": ("Controller", [("C","Snake Bite","basic","Acid canister that damages and makes enemies Vulnerable."),("Q","Poison Cloud","basic","Gas emitter that can be toggled on and off using fuel."),("E","Toxic Screen","signature","Long wall of gas emitters, toggled using fuel."),("X","Viper's Pit","ultimate","Large toxic cloud that persists while Viper stays inside it.")]),
 "Omen": ("Controller", [("C","Shrouded Step","basic","Short-range teleport."),("Q","Paranoia","basic","Shadow projectile that passes through walls and nearsights enemies hit."),("E","Dark Cover","signature","Shadow orbs placed as smokes; can travel through walls."),("X","From the Shadows","ultimate","Teleport to any location on the map.")]),
 "Astra": ("Controller", [("C","Gravity Well","basic","Star that pulls players in and makes them Vulnerable."),("Q","Nova Pulse","basic","Star that concusses players in its area."),("E","Nebula / Dissipate","signature","Turns a star into a smoke, or recalls it with a brief fake smoke."),("X","Astral Form / Cosmic Divide","ultimate","Astral Form places stars; Cosmic Divide creates a map-long wall that blocks bullets and dampens sound.")]),
 "Harbor": ("Controller", [("C","Storm Surge","basic","Throwable whirlpool that nearsights and slows enemies inside it (added in the patch 11.10 rework)."),("Q","Cove","basic","Water-shell smoke; per the 11.10 rework it can be reactivated to block bullets."),("E","High Tide","basic","Wall of water guided by the crosshair that blocks vision and slows players passing through."),("X","Reckoning","ultimate","Geyser pool that concusses enemies caught in successive strikes.")]),
 "Clove": ("Controller", [("C","Pick-Me-Up","basic","Absorb life force from an enemy Clove recently damaged or killed for temporary speed and health."),("Q","Meddle","basic","Fragment that decays the health of enemies in its area."),("E","Ruse","signature","Smokes placed from the tactical map; usable even after death."),("X","Not Dead Yet","ultimate","After dying, revive and must get a kill or assist quickly to stay alive.")]),
 "Miks": ("Controller", [("C","M-Pulse","basic","Throwable device that toggles between concuss and healing output. Two charges."),("Q","Harmonize","basic","Ally-targeted combat stim for Miks and the ally that refreshes on kills."),("E","Waveform","signature","Smokes placed with a map targeter."),("X","Bassquake","ultimate","Charged sonic blast forward that knocks back, deafens and slows players.")]),
 "Sova": ("Initiator", [("C","Owl Drone","basic","Pilotable drone that can fire a revealing dart."),("Q","Shock Bolt","basic","Explosive bolt that damages on impact; can bounce."),("E","Recon Bolt","signature","Bolt that reveals enemies in its line of sight."),("X","Hunter's Fury","ultimate","Up to three wall-piercing energy blasts that damage and reveal.")]),
 "Breach": ("Initiator", [("C","Aftershock","basic","Fusion charge that fires a damaging blast through a wall."),("Q","Flashpoint","basic","Blinding charge sent through a wall."),("E","Fault Line","signature","Charged seismic blast through walls that concusses in a line."),("X","Rolling Thunder","ultimate","Large cone quake that knocks up and concusses.")]),
 "Skye": ("Initiator", [("C","Regrowth","basic","Channelled heal for allies in range."),("Q","Trailblazer","basic","Controllable tiger that leaps to concuss."),("E","Guiding Light","signature","Controllable hawk that can be detonated to flash."),("X","Seekers","ultimate","Three seekers that track the nearest enemies and nearsight them.")]),
 "KAY/O": ("Initiator", [("C","FRAG/ment","basic","Explosive fragment that pulses damage."),("Q","FLASH/drive","basic","Flash grenade with throw and underhand options."),("E","ZERO/point","signature","Suppression blade that reveals and suppresses enemies in range."),("X","NULL/cmd","ultimate","Pulses suppression; KAY/O can be stabilised by allies if downed.")]),
 "Fade": ("Initiator", [("C","Prowler","basic","Steerable creature that nearsights the first enemy it reaches."),("Q","Seize","basic","Orb that tethers enemies in place and deafens and decays them."),("E","Haunt","signature","Watcher that reveals enemies in its line of sight."),("X","Nightfall","ultimate","Wave of nightmare energy that marks, deafens and decays enemies.")]),
 "Gekko": ("Initiator", [("C","Mosh Pit","basic","Throwable that spreads and explodes after a delay."),("Q","Wingman","basic","Creature that seeks enemies to concuss or plants/defuses the Spike."),("E","Dizzy","signature","Creature that blinds enemies in its line of sight."),("X","Thrash","ultimate","Steerable creature that detains enemies; Gekko's creatures can be reclaimed as globules.")]),
 "Tejo": ("Initiator", [("C","Stealth Drone","basic","Drone that can emit a pulse to reveal and suppress."),("Q","Special Delivery","basic","Sticky grenade that concusses; can be bounced."),("E","Guided Salvo","signature","Missiles targeted from the tactical map."),("X","Armageddon","ultimate","Wave of strikes along a path chosen on the map.")]),
 "Sage": ("Sentinel", [("C","Barrier Orb","basic","Solid wall that can be rotated before placing."),("Q","Slow Orb","basic","Orb that creates a slowing field."),("E","Healing Orb","signature","Heals an ally, or Sage herself more slowly."),("X","Resurrection","ultimate","Revives a dead ally.")]),
 "Cypher": ("Sentinel", [("C","Trapwire","basic","Hidden tripwire that reveals and restrains enemies who trip it."),("Q","Cyber Cage","basic","Remote cage that blocks vision and slows."),("E","Spycam","signature","Remote camera that can tag enemies with a revealing dart."),("X","Neural Theft","ultimate","Uses a dead enemy to reveal the locations of living enemies.")]),
 "Killjoy": ("Sentinel", [("C","Nanoswarm","basic","Covert grenade that releases a damaging swarm when activated."),("Q","Alarmbot","basic","Bot that chases nearby enemies and makes them Vulnerable."),("E","Turret","signature","Turret that fires at enemies in front of it."),("X","Lockdown","ultimate","Large device that detains enemies inside its radius after a wind-up.")]),
 "Chamber": ("Sentinel", [("C","Trademark","basic","Trap that slows enemies who enter its range."),("Q","Headhunter","basic","Heavy pistol."),("E","Rendezvous","signature","Teleport anchor Chamber can return to while in range."),("X","Tour De Force","ultimate","Custom sniper rifle; kills create a slowing field.")]),
 "Deadlock": ("Sentinel", [("C","GravNet","basic","Grenade that forces enemies to crouch and move slowly."),("Q","Sonic Sensor","basic","Sensor that concusses an area when it hears noise."),("E","Barrier Mesh","signature","Disc that creates barriers blocking movement."),("X","Annihilation","ultimate","Nanowire pulse that captures and pulls the first enemy hit.")]),
 "Vyse": ("Sentinel", [("C","Razorvine","basic","Hidden metal vine that slows and damages enemies moving through it."),("Q","Shear","basic","Hidden wall trap that rises behind an enemy."),("E","Arc Rose","signature","Flash placed on surfaces, can be fired through walls."),("X","Steel Garden","ultimate","Jams primary weapons of enemies in a large radius.")]),
 "Veto": ("Sentinel", [("C","Crosscut","basic","Places a vortex Veto can teleport to while in range and looking at it."),("Q","Chokehold","basic","Trap that holds enemies in place and deafens and decays them."),("E","Interceptor","signature","Destroys enemy utility that enters its area; can be shot."),("X","Evolution","ultimate","Becomes immune to debuffs and gains combat boosts and health regeneration.")]),
}

# Costs and ult points found in web research on 2026-12-01. Each value carries the
# key of the source that reported it (see COST_SOURCES). Older or conflicting
# figures were left out; the app shows "verify in-game" for anything missing.
COST_SOURCES = {
 "vgs": "https://valorant.gs (values read from game files, build 13.10)",
 "turbo_hush": "https://turbosmurfs.gg/article/valorant-hush-guide",
 "liq_veto": "https://liquipedia.net/valorant/Veto",
 "liq_1110": "https://liquipedia.net/valorant/Patch_11.10",
 "nb_chamber": "https://neuralboost.gg/blog/valorant-chamber-guide-abilities-role-and-where-he-sits-in-the-meta",
 "nb_omen": "https://neuralboost.gg/blog/valorant-omen-guide-abilities-smokes-and-why-he-is-bottom-tier",
 "nb_duelists": "https://neuralboost.gg/blog/every-valorant-duelist-ranked-by-what-they-actually-do",
 "pley_astra": "https://pley.gg/valorant/astra/",
 "turbo_econ": "https://turbosmurfs.gg/article/valorant-economy-guide",
 "zero1": "https://zero1.gg/games/valorant",
 "boostpirate": "https://boostpirate.com/guides/valorant-ult-orbs-and-economy-guide",
 "dodge_iso": "https://www.dodge.gg/en-US/valorant/news/iso-guide-2026",
}
COSTS = {  # agent -> {ability: (credits, source key)}
 "Hush": {"Flashbulb": (250, "vgs"), "Flow": (200, "vgs"), "Displacement": (0, "vgs")},
 "Veto": {"Crosscut": (200, "liq_veto"), "Interceptor": (0, "liq_veto")},
 "Harbor": {"High Tide": (300, "liq_1110")},
 "Chamber": {"Trademark": (200, "nb_chamber"), "Headhunter": ("100 per bullet", "nb_chamber")},
 "Omen": {"Shrouded Step": (100, "nb_omen"), "Paranoia": (250, "nb_omen"),
          "Dark Cover": ("first free, second 150", "nb_omen")},
 "Astra": {"Gravity Well": ("stars: 150 each", "pley_astra"), "Nova Pulse": ("stars: 150 each", "pley_astra"),
           "Nebula / Dissipate": ("stars: 150 each", "pley_astra")},
 "Sova": {"Owl Drone": (400, "turbo_econ")},
 "Jett": {"Tailwind": (0, "nb_duelists")},
 "Raze": {"Paint Shells": (0, "nb_duelists")},
 "Neon": {"High Gear": (0, "nb_duelists")},
 "Iso": {"Double Tap": (0, "nb_duelists")},
 "Waylay": {"Refract": (0, "nb_duelists")},
}
ULT_POINTS = {  # agent -> (points, source key)
 "Hush": (8, "turbo_hush"), "Veto": (7, "liq_veto"), "Chamber": (8, "vgs"),
 "Reyna": (7, "boostpirate"), "Phoenix": (7, "boostpirate"), "Iso": (7, "dodge_iso"),
 "Killjoy": (9, "zero1"), "Deadlock": (7, "zero1"),
}
NOTES = {
 "Reyna": "Empress raised from 6 to 7 ult points in patch 12.02.",
 "Phoenix": "Run It Back raised from 6 to 7 ult points in patch 13.02.",
 **{a: "Patch 13.00 cut this agent's signature cooldown from 60 s to 50 s."
    for a in ("Sova", "Fade", "Skye", "Breach", "KAY/O")},
}
RELEASED = {"Miks": "2026-03", "Hush": "2026-10-27", "Veto": "2025-10-07"}
DISPUTED = {"Harbor": "Key bindings after the 11.10 rework differ between sources (Cove/High Tide on Q/E)."}

SOURCES = [
 "https://liquipedia.net/valorant/Veto",
 "https://liquipedia.net/valorant/Patch_11.10",
 "https://www.dexerto.com/valorant/valorant-reveals-newest-agent-hush-a-telekinetic-duelist-from-china-3419784/",
 "https://valorant.gs/agents/hush/",
 "https://esports.gg/news/valorant/turn-up-the-music-with-miks-kit-valorants-newest-controller/",
 "https://www.strafe.com/articles/read/every-valorant-agent-release-date/",
]

ROLE_GUIDES = {
 "Duelist": "Self-sufficient entry fragger. Takes first contact and creates space for the team.",
 "Controller": "Cuts vision with smokes and walls to shape executes, retakes and post-plants.",
 "Initiator": "Gathers information and disrupts held angles so teammates can take fights.",
 "Sentinel": "Locks down space, watches flanks and slows pushes with traps and setups.",
}


def ability(agent, key, name, slot, desc):
    cost = COSTS.get(agent, {}).get(name)
    ult = ULT_POINTS.get(agent) if slot == "ultimate" else None
    src = cost[1] if cost else (ult[1] if ult else None)
    return {"key": key, "name": name, "slot": slot, "description": desc,
            "cost": cost[0] if cost else None, "ult_points": ult[0] if ult else None,
            "cost_source": COST_SOURCES[src] if src else None}


def main():
    agents = []
    for name, (role, abilities) in A.items():
        agents.append({
            "id": name.lower().replace("/", ""),
            "name": name,
            "role": role,
            "released": RELEASED.get(name),
            "abilities": [ability(name, k, n, s, d) for k, n, s, d in abilities],
            "patch_notes": NOTES.get(name),
            "verification": {
                "status": "disputed" if name in DISPUTED else "names_cross_checked",
                "checked": "2026-12-01",
                "note": DISPUTED.get(name, "Ability names and keys cross-checked against community sources. Costs are shown only where a 2026 source reported them; everything else: verify in-game."),
            },
        })
    out = {
        "knowledge_version": 1,
        "patch": "13.10",
        "snapshot_date": "2026-12-01",
        "attribution": "Agent and ability names are property of Riot Games. Summaries written for AIM.AI. AIM.AI is not affiliated with or endorsed by Riot Games.",
        "sources": SOURCES + sorted(set(COST_SOURCES.values())),
        "role_guides": ROLE_GUIDES,
        "agents": agents,
    }
    assert len(agents) == 30, len(agents)
    dest = Path(__file__).resolve().parents[1] / "data" / "agents" / "agents.json"
    dest.write_text(json.dumps(out, indent=1, ensure_ascii=False), encoding="utf-8")
    print("wrote", dest, len(agents))


if __name__ == "__main__":
    main()
