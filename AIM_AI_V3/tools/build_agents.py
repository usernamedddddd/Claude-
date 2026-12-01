"""Generate data/agents/agents.json and data/agents/status_effects.json.

Ability descriptions, agent tags and the status glossary come from the user's
"VALORANT AGENT DATABASE — AIM.AI V3" (snapshot 2026-12-01). Key bindings come
from the earlier community cross-check. Costs and ult points are kept only where
a 2026 source reported them (each stored with its URL); everything else stays
UNKNOWN. Per-ability flags are derived only from explicit wording in the
description; anything not stated stays "unknown".
"""
import json
import re
from pathlib import Path

UNKNOWN = "unknown"
PATCH = "13.10"
VERIFIED = "2026-12-01"

# agent: (role, agent tags, [(key, name, slot, description), ...])
A = {
 "Jett": ("Duelist", ["mobility", "smoke", "entry", "precision"], [
  ("—", "Drift", "passive", "Hold jump while falling to glide."),
  ("C", "Cloudburst", "basic", "Throw a short-duration smoke; steer it while traveling."),
  ("Q", "Updraft", "basic", "Propel Jett upward."),
  ("E", "Tailwind", "signature", "Dash in the direction of movement after activation requirements."),
  ("X", "Blade Storm", "ultimate", "Equip accurate throwing knives. Alternate fire throws remaining knives in a burst. Kills restore knives.")]),
 "Raze": ("Duelist", ["explosive", "displacement", "damage", "entry"], [
  ("C", "Boom Bot", "basic", "Deploy a ground robot that follows paths, detects enemies, and explodes on contact."),
  ("Q", "Blast Pack", "basic", "Throw a sticky explosive satchel; detonate to damage and launch players or Raze."),
  ("E", "Paint Shells", "signature", "Throw a cluster grenade that releases damaging submunitions."),
  ("X", "Showstopper", "ultimate", "Equip and fire a rocket launcher with heavy area damage.")]),
 "Phoenix": ("Duelist", ["flash", "healing", "wall", "entry"], [
  ("C", "Blaze", "basic", "Create a controllable fire wall that blocks vision and damages enemies; heals Phoenix."),
  ("Q", "Curveball", "basic", "Throw a left- or right-curving flash around corners."),
  ("E", "Hot Hands", "signature", "Throw a fireball that creates a damaging fire zone; heals Phoenix."),
  ("X", "Run It Back", "ultimate", "Mark a location and create a temporary second life; death or expiration returns Phoenix to the mark.")]),
 "Reyna": ("Duelist", ["flash", "healing", "dismiss", "dueling"], [
  ("—", "Soul Harvest", "passive", "Enemies damaged or killed by Reyna can leave Soul Orbs."),
  ("C", "Leer", "basic", "Send a destructible eye that nearsights enemies looking toward it."),
  ("Q", "Devour", "basic", "Consume a Soul Orb to rapidly heal; temporary overheal is possible."),
  ("E", "Dismiss", "signature", "Consume a Soul Orb to become intangible briefly."),
  ("X", "Empress", "ultimate", "Enter an empowered state with enhanced combat and Soul Orb effects; kills extend duration.")]),
 "Yoru": ("Duelist", ["deception", "teleport", "flash", "scouting"], [
  ("C", "Fakeout", "basic", "Deploy a decoy; enemies who shoot it are flashed."),
  ("Q", "Blindside", "basic", "Throw a dimensional fragment that bounces and detonates as a flash."),
  ("E", "Gatecrash", "signature", "Send or place a rift tether; activate to teleport."),
  ("X", "Dimensional Drift", "ultimate", "Enter another dimension to scout and reposition while protected from normal enemy interaction.")]),
 "Neon": ("Duelist", ["sprint", "movement", "concuss", "entry"], [
  ("C", "Fast Lane", "basic", "Fire parallel energy lines that create vision-blocking walls and damage enemies passing through."),
  ("Q", "Relay Bolt", "basic", "Throw an energy bolt that bounces once; impacts create concussive blasts."),
  ("E", "High Gear", "signature", "Sprint at high speed and use a charged slide to reposition."),
  ("X", "Overdrive", "ultimate", "Channel an electrical beam while moving quickly; eliminations extend duration under current rules.")]),
 "Iso": ("Duelist", ["shield", "wall", "vulnerable", "dueling"], [
  ("C", "Contingency", "basic", "Send a moving prismatic wall forward that blocks bullets."),
  ("Q", "Undercut", "basic", "Fire a molecular bolt through solid objects; applies Vulnerable."),
  ("E", "Double Tap", "signature", "Enter a focus state; eliminations create shootable energy orbs that grant a shield."),
  ("X", "Kill Contract", "ultimate", "Pull Iso and the first enemy hit into a one-versus-one dimensional duel.")]),
 "Waylay": ("Duelist", ["dash", "movement", "hinder", "entry"], [
  ("C", "Saturate", "basic", "Throw a cluster of light that Hinders enemies in its area."),
  ("Q", "Lightspeed", "basic", "Dash; can perform two dashes with directional restrictions or one alternate-fire dash."),
  ("E", "Refract", "signature", "Place a beacon and reactivate to return to it with temporary invulnerability; recharges through kills."),
  ("X", "Convergent Paths", "ultimate", "Project an expanding field that Hinders enemies while empowering Waylay's movement.")]),
 "Hush": ("Duelist", ["displacement", "flash", "mobility", "projectile control"], [
  ("—", "Telekinesis", "passive", "Interacts with weapons, the Spike, and certain objects from increased range."),
  ("C", "Flow", "basic", "Place a telekinetic anchor and propel Hush toward it; can briefly levitate when activated in midair."),
  ("Q", "Flashbulb", "basic", "Launch and redirect a flash projectile."),
  ("E", "Displacement", "signature", "Launch a steerable telekinetic projectile that pulls affected players and can concuss them."),
  ("X", "Suspension", "ultimate", "Launch and steer a projectile, then detonate it to lift affected enemies.")]),
 "Brimstone": ("Controller", ["smoke", "molotov", "stim", "area denial"], [
  ("C", "Stim Beacon", "basic", "Deploy a beacon that grants nearby allies a combat stim."),
  ("Q", "Incendiary", "basic", "Launch a molotov that creates a damaging fire zone."),
  ("E", "Sky Smoke", "signature", "Use the tactical map to select orbital smoke locations."),
  ("X", "Orbital Strike", "ultimate", "Target an area for a sustained high-damage orbital beam.")]),
 "Viper": ("Controller", ["smoke", "wall", "decay", "post-plant"], [
  ("—", "Toxin", "passive", "Shared toxin resource powers Poison Cloud and Toxic Screen."),
  ("C", "Snake Bite", "basic", "Launch an acid canister that creates a damaging and Vulnerable-applying field."),
  ("Q", "Poison Cloud", "basic", "Deploy a gas emitter that activates as a smoke sphere."),
  ("E", "Toxic Screen", "signature", "Deploy a long gas wall that blocks vision."),
  ("X", "Viper's Pit", "ultimate", "Emit a large toxic cloud that obscures and decays enemies.")]),
 "Omen": ("Controller", ["smoke", "teleport", "nearsight", "lurk"], [
  ("C", "Shrouded Step", "basic", "Teleport a short distance after a brief channel."),
  ("Q", "Paranoia", "basic", "Send a shadow projectile forward that nearsights players."),
  ("E", "Dark Cover", "signature", "Place a long-range smoke sphere using a targeting view."),
  ("X", "From the Shadows", "ultimate", "Select a location anywhere on the map and teleport there; arrival can be interrupted.")]),
 "Astra": ("Controller", ["global utility", "smoke", "concuss", "pull", "wall"], [
  ("—", "Astral Form", "passive", "Enter an overhead view to place Stars around the map."),
  ("C", "Gravity Well", "basic", "Activate a Star to pull players toward its center and apply Vulnerable."),
  ("Q", "Nova Pulse", "basic", "Activate a Star to charge and concuss players."),
  ("E", "Nebula", "signature", "Activate a Star to create a smoke sphere."),
  ("E alt", "Dissipate", "signature", "Recall a Star; creates a brief fake smoke at its former location."),
  ("X", "Cosmic Divide", "ultimate", "Create a large wall that blocks bullets and dampens sound.")]),
 "Harbor": ("Controller", ["water wall", "shield", "area disruption", "smoke"], [
  ("C", "Storm Surge", "basic", "Send a water-based surge that disrupts affected enemies."),
  ("Q", "Cove", "basic", "Throw a sphere of water that creates a bullet-blocking water shield."),
  ("E", "High Tide", "basic", "Create a steerable water wall that blocks vision and slows players hit."),
  ("X", "Reckoning", "ultimate", "Create a large water field that targets enemies with successive geyser strikes and concusses them.")]),
 "Clove": ("Controller", ["smoke", "decay", "healing", "post-death utility"], [
  ("C", "Pick-Me-Up", "basic", "Absorb life force from an enemy Clove damaged or killed; grants temporary overheal and movement speed."),
  ("Q", "Meddle", "basic", "Throw a fragment that detonates after a delay and applies Decay."),
  ("E", "Ruse", "signature", "Place smoke markers and deploy smoke spheres; can be used for a limited time after death."),
  ("X", "Not Dead Yet", "ultimate", "Return temporarily from death; secure a kill or damaging assist within the allowed window to remain alive.")]),
 "Miks": ("Controller", ["smoke", "heal", "stim", "knockback", "sound"], [
  ("C", "M-Pulse", "basic", "Throw a sound device; toggle between a concussive effect and healing before deployment."),
  ("Q", "Harmonize", "basic", "Target an ally to grant both that ally and Miks a Combat Stim. Alternate fire can apply it to Miks alone."),
  ("E", "Waveform", "signature", "Use a map targeter to select locations and deploy smoke screens."),
  ("X", "Bassquake", "ultimate", "Release a forward sonic wave that knocks back, deafens, and slows affected players.")]),
 "Sova": ("Initiator", ["recon", "reveal", "drone", "damage", "wall penetration"], [
  ("C", "Owl Drone", "basic", "Pilot a drone and fire a tracking dart to reveal an enemy."),
  ("Q", "Shock Bolt", "basic", "Fire a bolt that detonates in a damaging electrical pulse; can bounce."),
  ("E", "Recon Bolt", "signature", "Fire a recon arrow that reveals enemies in line of sight; can bounce and be destroyed."),
  ("X", "Hunter's Fury", "ultimate", "Fire up to three penetrating energy blasts through the map; damages and reveals enemies hit.")]),
 "Breach": ("Initiator", ["flash", "concuss", "wall penetration", "entry"], [
  ("C", "Aftershock", "basic", "Fire an explosive charge through terrain; damages players in its area."),
  ("Q", "Flashpoint", "basic", "Fire a flash charge through a wall."),
  ("E", "Fault Line", "signature", "Charge and release a seismic wave in a line; concusses players."),
  ("X", "Rolling Thunder", "ultimate", "Send a large seismic wave through terrain that knocks up and concusses affected players.")]),
 "Skye": ("Initiator", ["flash", "heal", "recon", "concuss"], [
  ("C", "Regrowth", "basic", "Channel healing for nearby allies in line of sight; cannot heal Skye."),
  ("Q", "Trailblazer", "basic", "Control a creature; leap to concuss and damage enemies it hits."),
  ("E", "Guiding Light", "signature", "Control a hawk flash; detonate it to blind enemies looking toward it."),
  ("X", "Seekers", "ultimate", "Release three seekers that track nearby enemies and nearsight targets reached.")]),
 "KAY/O": ("Initiator", ["suppression", "flash", "damage", "anti-utility"], [
  ("C", "FRAG/ment", "basic", "Throw an explosive fragment that creates repeated damaging pulses."),
  ("Q", "FLASH/drive", "basic", "Throw a flash grenade with different primary and alternate fuse behavior."),
  ("E", "ZERO/point", "signature", "Throw a suppression blade that sticks to a surface and suppresses enemies in its radius."),
  ("X", "NULL/cmd", "ultimate", "Emit suppression pulses and gain combat stim; allies can revive KAY/O if downed during the ultimate.")]),
 "Fade": ("Initiator", ["recon", "tracking", "nearsight", "decay", "deafen"], [
  ("C", "Prowler", "basic", "Send a controllable creature forward that tracks enemies and nearsights targets."),
  ("Q", "Seize", "basic", "Throw a nightmare orb that tethers enemies and applies disruptive effects."),
  ("E", "Haunt", "signature", "Throw an eye that reveals enemies and marks trails; can be destroyed."),
  ("X", "Nightfall", "ultimate", "Send a wave through terrain that marks trails, deafens, and applies Decay.")]),
 "Gekko": ("Initiator", ["flash", "concuss", "plant", "defuse", "damage", "repeatable utility"], [
  ("—", "Globules", "passive", "Used creatures can leave recoverable globules for reuse after cooldown."),
  ("C", "Mosh Pit", "basic", "Throw a grenade that spreads across an area and detonates for damage."),
  ("Q", "Wingman", "basic", "Send a creature forward to concuss an enemy; can plant or defuse the Spike when directed. Recoverable after cooldown."),
  ("E", "Dizzy", "signature", "Send a creature forward; it fires plasma at enemies in sight and blinds them."),
  ("X", "Thrash", "ultimate", "Control a creature, lunge at a target area, and detain enemies in its blast.")]),
 "Tejo": ("Initiator", ["recon", "suppression", "concuss", "missiles", "area denial"], [
  ("C", "Stealth Drone", "basic", "Pilot a drone that tags/reveals enemies and suppresses their abilities."),
  ("Q", "Special Delivery", "basic", "Throw a sticky concussive grenade; alternate fire can make it bounce once."),
  ("E", "Guided Salvo", "signature", "Select target locations and launch missiles at them."),
  ("X", "Armageddon", "ultimate", "Select a path on a tactical map and send a wave of explosives along it.")]),
 "Sage": ("Sentinel", ["heal", "revive", "wall", "slow"], [
  ("C", "Barrier Orb", "basic", "Create a solid wall; rotate before placement."),
  ("Q", "Slow Orb", "basic", "Throw an orb that creates a slowing field."),
  ("E", "Healing Orb", "signature", "Heal Sage or a teammate over time."),
  ("X", "Resurrection", "ultimate", "Revive a dead teammate after a channel.")]),
 "Cypher": ("Sentinel", ["recon", "trap", "surveillance", "smoke", "flank watch"], [
  ("C", "Trapwire", "basic", "Place a hidden tripwire between surfaces; enemies crossing it are revealed and restrained/dazed if not destroyed."),
  ("Q", "Cyber Cage", "basic", "Place a remote-activated cage that blocks vision and slows enemies passing through."),
  ("E", "Spycam", "signature", "Place and remotely control a camera; fire a tracking dart."),
  ("X", "Neural Theft", "ultimate", "Use an enemy corpse to reveal locations of remaining living enemies.")]),
 "Killjoy": ("Sentinel", ["trap", "damage", "automated defense", "vulnerable"], [
  ("C", "Nanoswarm", "basic", "Place a hidden grenade and remotely activate a damaging swarm."),
  ("Q", "Alarmbot", "basic", "Deploy a bot that hunts nearby enemies and applies Vulnerable."),
  ("E", "Turret", "signature", "Deploy a turret that automatically fires at enemies in its detection arc."),
  ("X", "Lockdown", "ultimate", "Deploy a device that detains enemies in a large radius after a windup; device can be destroyed.")]),
 "Chamber": ("Sentinel", ["teleport", "sniper", "trap", "precision"], [
  ("C", "Trademark", "basic", "Place a trap that detects enemies and creates a slowing field."),
  ("Q", "Headhunter", "basic", "Equip a powerful custom pistol; alternate fire aims down sights."),
  ("E", "Rendezvous", "signature", "Place teleport anchors; teleport between them while in range and on the ground."),
  ("X", "Tour De Force", "ultimate", "Equip a powerful custom sniper rifle; kills create a slowing field.")]),
 "Deadlock": ("Sentinel", ["sound detection", "concuss", "barrier", "trap"], [
  ("C", "GravNet", "basic", "Throw a net grenade that forces affected enemies to crouch and move slowly until removed."),
  ("Q", "Sonic Sensor", "basic", "Place a sensor that detects significant enemy sound and triggers a concussive effect."),
  ("E", "Barrier Mesh", "signature", "Throw a disc that creates movement-blocking barrier segments."),
  ("X", "Annihilation", "ultimate", "Fire nanowires that capture the first enemy hit and pull them along a path; cocoon can be destroyed.")]),
 "Vyse": ("Sentinel", ["flash", "wall", "trap", "weapon disruption"], [
  ("C", "Razorvine", "basic", "Place a hidden liquid-metal nest; activate it to spread damaging, slowing razor wire."),
  ("Q", "Shear", "basic", "Place a hidden wall trap; triggering it creates a temporary wall that splits the push."),
  ("E", "Arc Rose", "signature", "Place a hidden flash device on a surface; activate it to blind enemies looking toward it."),
  ("X", "Steel Garden", "ultimate", "Release liquid-metal thorns that jam enemies' primary weapons in the affected area.")]),
 "Veto": ("Sentinel", ["anti-utility", "teleport", "trap", "defensive empowerment"], [
  ("C", "Crosscut", "basic", "Place a vortex anchor and teleport to it while in range; placement/replacement rules are phase-limited."),
  ("Q", "Chokehold", "basic", "Place a hidden trap that seizes enemies and applies disruptive effects."),
  ("E", "Interceptor", "signature", "Place and activate a device that destroys qualifying enemy utility entering its radius for a limited duration."),
  ("X", "Evolution", "ultimate", "Mutate into an empowered form with strong resistance to many debuffs, combat stim, and health regeneration.")]),
}

# Where the supplied database and the earlier cross-check disagree, the slot from
# the cross-check is kept and the disagreement is recorded on the ability.
SLOT_CONFLICTS = {
 ("Phoenix", "Curveball"): "Supplied database lists Curveball as the signature; community sources list Hot Hands (E) as signature and Curveball as a 250-credit basic. Verify in-game.",
 ("Phoenix", "Hot Hands"): "Supplied database lists this as a basic ability; community sources list it as the signature (E). Verify in-game.",
 ("Deadlock", "GravNet"): "Supplied database lists GravNet as the signature; earlier cross-check has Barrier Mesh (E) as signature. Verify in-game.",
 ("Deadlock", "Barrier Mesh"): "Supplied database lists this as a basic ability; earlier cross-check has it as the signature (E). Verify in-game.",
}
ABILITY_NOTES = {
 ("Iso", "Undercut"): "Some sources name this debuff Fragile rather than Vulnerable.",
 ("Harbor", "Cove"): "Key binding after the patch 11.10 rework differs between sources.",
 ("Harbor", "High Tide"): "Key binding after the patch 11.10 rework differs between sources.",
}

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
COSTS = {  # agent -> {ability: (credits, source key)}; community figures, not official
 "Hush": {"Flashbulb": (250, "vgs"), "Flow": (200, "vgs"), "Displacement": (0, "vgs")},
 "Veto": {"Crosscut": (200, "liq_veto"), "Interceptor": (0, "liq_veto")},
 "Harbor": {"High Tide": (300, "liq_1110")},
 "Chamber": {"Trademark": (200, "nb_chamber"), "Headhunter": ("100 per bullet", "nb_chamber")},
 "Omen": {"Shrouded Step": (100, "nb_omen"), "Paranoia": (250, "nb_omen"),
          "Dark Cover": ("first free, second 150", "nb_omen")},
 "Astra": {n: ("stars: 150 each", "pley_astra") for n in ("Gravity Well", "Nova Pulse", "Nebula")},
 "Sova": {"Owl Drone": (400, "turbo_econ")},
 "Jett": {"Tailwind": (0, "nb_duelists")},
 "Raze": {"Paint Shells": (0, "nb_duelists")},
 "Neon": {"High Gear": (0, "nb_duelists")},
 "Iso": {"Double Tap": (0, "nb_duelists")},
 "Waylay": {"Refract": (0, "nb_duelists")},
}
ULT_POINTS = {
 "Hush": (8, "turbo_hush"), "Veto": (7, "liq_veto"), "Chamber": (8, "vgs"),
 "Reyna": (7, "boostpirate"), "Phoenix": (7, "boostpirate"), "Iso": (7, "dodge_iso"),
 "Killjoy": (9, "zero1"), "Deadlock": (7, "zero1"),
}
PATCH_NOTES = {
 "Reyna": "Empress raised from 6 to 7 ult points in patch 12.02.",
 "Phoenix": "Run It Back raised from 6 to 7 ult points in patch 13.02.",
 **{a: "Patch 13.00 cut this agent's signature cooldown from 60 s to 50 s."
    for a in ("Sova", "Fade", "Skye", "Breach", "KAY/O")},
}
RELEASED = {"Miks": "2026-03", "Hush": "2026-10-27", "Veto": "2025-10-07"}

STATUS_EFFECTS = {
 "blind": ("BLIND / FLASH", "Disrupts or obscures vision.", ["flash", "blind"]),
 "concuss": ("CONCUSS", "Impairs movement, aim, and combat control.", ["concuss"]),
 "decay": ("DECAY", "Temporarily reduces health; health returns after the effect ends subject to game rules.", ["decay"]),
 "deafen": ("DEAFEN", "Greatly reduces or removes audible information.", ["deafen"]),
 "detain": ("DETAIN", "Restricts enemy actions and movement.", ["detain"]),
 "hinder": ("HINDER", "Strongly reduces movement and weapon handling.", ["hinder"]),
 "nearsight": ("NEARSIGHT", "Restricts effective vision range.", ["nearsight"]),
 "reveal": ("REVEAL", "Exposes enemy position through visual or tracking information.", ["reveal", "tracking dart", "tags/reveals"]),
 "slow": ("SLOW", "Reduces movement speed.", ["slow"]),
 "suppress": ("SUPPRESS", "Temporarily disables enemy agent abilities.", ["suppress"]),
 "vulnerable": ("VULNERABLE", "Causes an affected player to take increased damage.", ["vulnerable"]),
 "displacement": ("DISPLACEMENT", "Moves or pulls a player from their position.", ["pull", "knock", "launch players", "lift"]),
 "smoke": ("SMOKE", "Vision-blocking sphere or field.", ["smoke"]),
 "wall": ("WALL", "Vision-blocking or movement-blocking barrier.", ["wall", "barrier"]),
}
EXTRA_TAGS = {  # tactical words that are not status effects
 "heal": ["heal", "overheal", "regeneration"], "teleport": ["teleport"], "damage": ["damag", "explo"],
 "trap": ["trap", "tripwire"], "stim": ["stim"], "recon": ["recon", "drone", "camera", "eye that reveals"],
 "mobility": ["dash", "propel", "sprint", "glide", "upward"], "shield": ["shield"],
 "anti-utility": ["destroys qualifying enemy utility", "suppress"], "revive": ["revive", "return temporarily from death"],
}

ALLY_WORDS = ("ally", "allies", "teammate")
ENEMY_WORDS = ("enemy", "enemies", "players")
THROUGH_WALLS = ("through terrain", "through solid objects", "through a wall", "through the map", "through walls")
SOURCE_URL = "https://playvalorant.com/en-us/agents/{}/"
SOURCES = ["https://playvalorant.com/en-us/agents/", "https://playvalorant.com/en-us/news/game-updates/",
           "https://wiki.valorant.com/en-us/Agents"]


def slug(name: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")


def flag(text: str, words) -> str:
    return True if any(w in text for w in words) else UNKNOWN


def ability(agent: str, key: str, name: str, slot: str, desc: str) -> dict:
    low = desc.lower()
    cost = COSTS.get(agent, {}).get(name)
    ult = ULT_POINTS.get(agent) if slot == "ultimate" else None
    src = cost[1] if cost else (ult[1] if ult else None)
    tags = [k for k, (_n, _d, words) in STATUS_EFFECTS.items() if any(w in low for w in words)]
    tags += [k for k, words in EXTRA_TAGS.items() if any(w in low for w in words) and k not in tags]
    notes = [n for n in (SLOT_CONFLICTS.get((agent, name)), ABILITY_NOTES.get((agent, name))) if n]
    return {
        "ability_id": f"{slug(agent)}.{slug(name)}",
        "display_name": name,
        "key": key,
        "slot_type": slot,
        "description": desc,
        "tactical_tags": tags,
        "affects_allies": flag(low, ALLY_WORDS),
        "affects_enemies": flag(low, ENEMY_WORDS),
        "deployable": flag(low, ("deploy", "place")),
        "recoverable": flag(low, ("recoverable", "recall")),
        "requires_line_of_sight": True if "line of sight" in low or "in sight" in low or "looking toward" in low else UNKNOWN,
        "can_pass_through_walls": flag(low, THROUGH_WALLS),
        "cost": cost[0] if cost else UNKNOWN,
        "ult_points": ult[0] if ult else (UNKNOWN if slot == "ultimate" else None),
        "cost_source": COST_SOURCES[src] if src else None,
        "notes": " ".join(notes),
    }


def main():
    agents = []
    for name, (role, tags, abilities) in A.items():
        conflicts = [n for (ag, _a), n in SLOT_CONFLICTS.items() if ag == name]
        agents.append({
            "agent_id": slug(name).replace("-", ""),
            "display_name": name,
            "role": role,
            "tags": tags,
            "released": RELEASED.get(name),
            "abilities": [ability(name, *ab) for ab in abilities],
            "patch_notes": PATCH_NOTES.get(name),
            "patch_version_verified": PATCH,
            "last_verified_date": VERIFIED,
            "source_url": SOURCE_URL.format(slug(name)),
            "verification": {
                "status": "disputed" if conflicts or name == "Harbor" else "names_cross_checked",
                "note": "Descriptions from the user-supplied AIM.AI V3 agent database (2026-12-01). "
                        "Costs only where a 2026 community source reported them; all other numbers UNKNOWN. "
                        "Use Riot's patch notes as the authority.",
            },
        })
    assert len(agents) == 30, len(agents)
    out = {
        "knowledge_version": 3, "patch": PATCH, "snapshot_date": VERIFIED,
        "unknown_value": UNKNOWN,
        "attribution": "Agent and ability names are property of Riot Games. AIM.AI is not affiliated with or endorsed by Riot Games.",
        "flag_rule": "Ability flags are derived from explicit wording in the description; anything not stated is 'unknown'.",
        "sources": SOURCES + sorted(set(COST_SOURCES.values())),
        "role_guides": {
            "Duelist": "Self-sufficient entry fragger. Takes first contact and creates space for the team.",
            "Controller": "Cuts vision with smokes and walls to shape executes, retakes and post-plants.",
            "Initiator": "Gathers information and disrupts held angles so teammates can take fights.",
            "Sentinel": "Locks down space, watches flanks and slows pushes with traps and setups.",
        },
        "agents": agents,
    }
    root = Path(__file__).resolve().parents[1] / "data" / "agents"
    (root / "agents.json").write_text(json.dumps(out, indent=1, ensure_ascii=False), encoding="utf-8")
    glossary = {"snapshot_date": VERIFIED, "effects": [
        {"id": k, "name": n, "description": d} for k, (n, d, _w) in STATUS_EFFECTS.items()]}
    (root / "status_effects.json").write_text(json.dumps(glossary, indent=1, ensure_ascii=False), encoding="utf-8")
    print("wrote", root, len(agents), "agents")


if __name__ == "__main__":
    main()
