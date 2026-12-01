"""Generate data/maps/maps.json.

Only facts that are widely documented are bundled: site count, signature
mechanics, setting and the most common community callouts. No coordinates or
geometry are bundled; interactive annotations use a minimap image the user
supplies. Tactical sections start empty and are filled with the user's notes.
"""
import json
from pathlib import Path

from map_playbooks import EXTRA_CALLOUTS, PLAYBOOKS

COMPETITIVE_POOL = ["abyss", "bind", "corrode", "haven", "lotus", "summit", "sunset"]
POOL_NOTE = "Competitive pool per community sources for Season 2026 Act 6 (patch 13.08, unchanged through 13.10 per sources). Verify against Riot's patch notes."

M = {
 "Abyss": ("A/B", "Map without outer walls on its edges: players can fall off the map.", "", []),
 "Ascent": ("A/B", "Large open Mid; mechanical doors on both sites can be closed and broken.", "Venice, Italy",
   [("A","A Main"),("A","A Site"),("A","Generator"),("A","Heaven"),("A","Hell"),("A","Tree"),("A","Wine"),("A","Garden"),
    ("Mid","Mid Courtyard"),("Mid","Catwalk"),("Mid","Market"),("Mid","Pizza"),("B","B Main"),("B","B Site"),("B","Boathouse"),("B","Lane"),("B","Stairs")]),
 "Bind": ("A/B", "No Mid lane; one-way teleporters link the attacker side of each site.", "Morocco",
   [("A","A Short"),("A","Showers"),("A","A Lamps"),("A","Heaven"),("A","U-Hall"),("A","Truck"),
    ("B","Hookah"),("B","B Long"),("B","B Garden"),("B","Elbow"),("B","B Window"),("Both","Teleporter")]),
 "Breeze": ("A/B", "Large open areas with long sightlines.", "Caribbean",
   [("A","A Cave"),("A","A Hall"),("A","A Shop"),("A","A Bridge"),("A","Metal Doors"),("Mid","Mid Pillar"),("Mid","Mid Nest"),("Mid","Wood Doors"),
    ("B","B Main"),("B","B Back"),("B","B Tunnel"),("B","B Elbow"),("B","B Window")]),
 "Corrode": ("A/B", "Two-site map added in 2025.", "", []),
 "Fracture": ("A/B", "H-shaped map: attackers can approach both sites from either side; a zipline links the two halves of the attacker spawn.", "",
   [("A","A Main"),("A","A Rope"),("A","A Drop"),("A","A Hall"),("A","A Dish"),("B","B Arcade"),("B","B Bench"),("B","B Canteen"),("B","B Tower"),("Mid","Generator")]),
 "Haven": ("A/B/C", "Three Spike sites.", "Bhutan",
   [("A","A Long"),("A","A Short"),("A","A Sewer"),("A","A Lobby"),("A","Heaven"),("A","Hell"),("Mid","Mid Courtyard"),("Mid","Mid Window"),
    ("Mid","Garage"),("B","B Site"),("C","C Long"),("C","C Link"),("C","C Lobby")]),
 "Icebox": ("A/B", "Ziplines for vertical movement on both sites.", "Russia",
   [("A","A Belt"),("A","A Pipes"),("A","A Rafters"),("A","A Nest"),("A","A Screen"),("Mid","Mid Boiler"),("Mid","Mid Blue"),("Mid","Mid Pallet"),
    ("Mid","Kitchen"),("B","B Yellow"),("B","B Orange"),("B","B Green"),("B","B Snowman"),("B","B Fence"),("B","Tube"),("B","B Hall")]),
 "Lotus": ("A/B/C", "Three Spike sites with rotating doors and a destructible wall.", "India",
   [("A","A Main"),("A","A Root"),("A","A Rubble"),("A","A Tree"),("A","A Hut"),("A","A Drop"),("B","B Main"),("B","B Upper"),
    ("C","C Mound"),("C","C Waterfall"),("C","C Bend"),("C","C Hall")]),
 "Pearl": ("A/B", "Underwater city with no special map mechanics.", "Lisbon, Portugal",
   [("A","A Main"),("A","A Art"),("A","A Flowers"),("A","A Secret"),("Mid","Mid Plaza"),("Mid","Mid Shops"),("Mid","Mid Doors"),
    ("B","B Main"),("B","B Ramp"),("B","B Tower"),("B","B Hall"),("B","B Club")]),
 "Split": ("A/B", "Ropes give vertical access on both sites and Mid.", "Tokyo, Japan",
   [("A","A Main"),("A","A Ramps"),("A","A Heaven"),("A","A Rafters"),("A","A Sewer"),("Mid","Mid Mail"),("Mid","Mid Vents"),("Mid","Mid Top"),
    ("Mid","Mid Bottom"),("B","B Main"),("B","B Garage"),("B","B Heaven"),("B","B Rafters"),("B","B Alley"),("B","B Tower")]),
 "Summit": ("A/B", "Three-lane map. Droppable walls on A, B and Mid permanently cut sightlines and rotations for the rest of the round once dropped.", "Zhangjiajie, China", []),
 "Sunset": ("A/B", "Two-site map with a contested Mid.", "Los Angeles, USA",
   [("A","A Main"),("A","A Alley"),("A","A Elbow"),("Mid","Mid Top"),("Mid","Mid Courtyard"),("Mid","Mid Tiles"),("B","B Main"),("B","B Market"),("B","B Boba")]),
}
RELEASES = {"Summit": "2026-06 (patch 13.00)"}

TACTICAL_SECTIONS = ["Site information", "Mid control", "Attack routes", "Defensive routes",
                     "Rotation paths", "Common angles", "Chokepoints", "Plant locations",
                     "Retake strategies", "Post-plant strategies", "Agent utility setups"]


def main():
    maps = []
    for name, (sites, mech, setting, calls) in M.items():
        mid = name.lower()
        status = "community_common" if calls else "not_bundled"
        if not calls and mid in EXTRA_CALLOUTS:
            calls, status = EXTRA_CALLOUTS[mid], "partial_from_guides"
        maps.append({
            "id": mid, "name": name, "sites": sites.split("/"),
            "mechanics": mech, "setting": setting or None,
            "released": RELEASES.get(name),
            "competitive": mid in COMPETITIVE_POOL,
            "callouts": [{"area": a, "name": n} for a, n in calls],
            "callout_status": status,
            "tactical": {},
            "playbook": PLAYBOOKS.get(mid),
        })
    out = {
        "knowledge_version": 2, "patch": "13.10",
        "playbook_note": "Community playbooks gathered from web guides and stats sites on 2026-12-01. Each item links its source; sources often disagree and pick/win rates were not independently verified.", "snapshot_date": "2026-12-01",
        "competitive_pool": COMPETITIVE_POOL, "pool_note": POOL_NOTE,
        "tactical_sections": TACTICAL_SECTIONS,
        "attribution": "Map names and callouts are used for reference; maps are property of Riot Games. AIM.AI is not affiliated with Riot Games. No map geometry or coordinates are bundled.",
        "sources": ["https://dotesports.com/valorant/news/valorants-competitive-map-pool-rotation-explained",
                    "https://valorantmaps.gg/rotation",
                    "https://www.thespike.gg/valorant/news/valorant-new-map-summit-release-details/8274"],
        "maps": maps,
    }
    assert len(maps) == 13
    dest = Path(__file__).resolve().parents[1] / "data" / "maps" / "maps.json"
    dest.write_text(json.dumps(out, indent=1, ensure_ascii=False), encoding="utf-8")
    print("wrote", dest)


if __name__ == "__main__":
    main()
