import json

import pytest

from app.maps.knowledge import ROLES, KnowledgeError, validate_agents
from app.strategies.repo import composition_warnings, role_balance


def test_roster_and_maps(ctx):
    k = ctx.knowledge
    assert len(k.agents) == 30
    assert len(k.maps) == 13
    counts = {r: len(k.agent_list(role=r)) for r in ROLES}
    assert counts == {"Duelist": 9, "Controller": 7, "Initiator": 7, "Sentinel": 7}
    assert {m["id"] for m in k.competitive_pool()} == {
        "abyss", "bind", "corrode", "haven", "lotus", "summit", "sunset"}
    expected = {"abyss", "ascent", "bind", "breeze", "corrode", "fracture", "haven",
                "icebox", "lotus", "pearl", "split", "summit", "sunset"}
    assert set(k.maps) == expected
    for m in k.maps.values():  # no geometry is bundled
        assert "coordinates" not in json.dumps(m)


def test_search(ctx):
    k = ctx.knowledge
    assert [a["name"] for a in k.agent_list("updraft")] == ["Jett"]
    assert [m["name"] for m in k.map_list("teleporter")] == ["Bind"]
    assert all(a["role"] == "Sentinel" for a in k.agent_list(role="Sentinel"))
    assert k.agent_by_name("kay/o")["name"] == "KAY/O"
    snippets = k.search("What does Sova's Recon Bolt do on Haven?")
    assert any("Recon Bolt" in s for s in snippets) and any("Haven" in s for s in snippets)


def test_validation_catches_bad_role():
    with pytest.raises(KnowledgeError):
        validate_agents({"agents": [{"id": "x", "name": "X", "role": "Tank", "abilities": []}]})


def test_notes_survive_and_clear(ctx):
    k = ctx.knowledge
    k.set_note("map", "bind", "Attack routes", "Hookah rush")
    assert k.note("map", "bind", "Attack routes") == "Hookah rush"
    k.set_note("map", "bind", "Attack routes", "  ")
    assert k.note("map", "bind", "Attack routes") == ""


def test_annotations(ctx):
    k = ctx.knowledge
    aid = k.add_annotation("haven", 0.5, 0.25, "Smoke C long", "smoke")
    assert k.annotations("haven")[0]["label"] == "Smoke C long"
    with pytest.raises(ValueError):
        k.add_annotation("haven", 1.5, 0, "bad")
    k.delete_annotation(aid)
    assert k.annotations("haven") == []


def test_lineup_crud_and_filters(ctx):
    r = ctx.lineups
    lid = r.create({"title": "B site recon", "map": "Bind", "agent": "Sova", "side": "attack",
                    "site": "B", "ability": "Recon Bolt", "ability_type": "recon",
                    "category": "execute", "difficulty": 2, "videos": ["https://example.com/v"],
                    "source": "my own"})
    r.create({"title": "A smoke", "map": "Haven", "agent": "Omen", "side": "defense",
              "category": "retake", "difficulty": 4})
    assert r.get(lid)["videos"] == ["https://example.com/v"]
    r.update(lid, {"notes": "jump throw", "difficulty": 3})
    assert r.get(lid)["difficulty"] == 3
    assert [x["id"] for x in r.search(map="bind")] == [lid]
    assert len(r.search(text="jump")) == 1
    assert len(r.search(side="defense", category="retake")) == 1
    r.set_favorite(lid, True)
    assert [x["id"] for x in r.search(favorites_only=True)] == [lid]
    with pytest.raises(ValueError):
        r.create({"title": "", "map": "Bind", "agent": "Sova"})
    with pytest.raises(ValueError):
        r.update(lid, {"difficulty": 9})
    r.delete(lid)
    assert r.get(lid) is None


def test_lineup_image_attach(ctx, tmp_path):
    img = tmp_path / "shot.png"
    img.write_bytes(b"\x89PNG")
    stored = ctx.lineups.attach_image(str(img))
    assert stored != str(img)
    with pytest.raises(ValueError):
        ctx.lineups.attach_image(str(tmp_path / "x.exe"))


def test_strategy_save_export_import(ctx, tmp_path):
    comp = [{"agent": "Omen", "player": "Ana"}, {"agent": "Sova", "player": "Ben"},
            {"agent": "Jett", "player": "Cy"}, {"agent": "Killjoy", "player": "Di"},
            {"agent": "Breach", "player": "Ed"}]
    sid = ctx.strategies.create({
        "name": "B split", "map": "Bind", "side": "attack", "kind": "execute",
        "composition": comp,
        "steps": [{"timing": "0:40", "player": "Ana", "agent": "Omen", "ability": "Dark Cover",
                   "target": "Elbow"}],
        "annotations": [{"x": 0.3, "y": 0.6, "label": "Smoke", "kind": "smoke"}]})
    s = ctx.strategies.get(sid)
    assert s["composition"][0]["player"] == "Ana"
    assert role_balance(s["composition"], ctx.knowledge.agents)["Controller"] == 1
    assert composition_warnings(s["composition"], ctx.knowledge.agents) == []
    md = ctx.strategies.export(sid, tmp_path / "s.md").read_text()
    assert "Dark Cover" in md
    p = ctx.strategies.export(sid, tmp_path / "s.json")
    new = ctx.strategies.import_file(p)
    assert ctx.strategies.get(new)["steps"] == s["steps"]
    with pytest.raises(ValueError):
        ctx.strategies.create({"name": "x", "map": "Bind", "composition": comp + comp[:1]})
    with pytest.raises(ValueError):
        ctx.strategies.create({"name": "x", "map": "Bind", "side": "middle"})


def test_composition_warnings(ctx):
    comp = [{"agent": n} for n in ("Jett", "Raze", "Reyna", "Sova", "Sage")]
    w = composition_warnings(comp, ctx.knowledge.agents)
    assert any("Controller" in x for x in w) and any("Duelists" in x for x in w)


def test_playbook(ctx):
    p = ctx.playbook
    eid = p.create("mistake", "Peeked without util", "Wait for flash", map="Bind")
    p.update(eid, body="Wait for the flash", favorite=1)
    assert p.list("mistake")[0]["body"] == "Wait for the flash"
    assert len(p.list(text="flash")) == 1
    with pytest.raises(ValueError):
        p.create("nope", "x")
    p.delete(eid)
    assert p.list() == []


def test_custom_scenario(ctx):
    from app.aim_engine.exercises import EXERCISES
    from dataclasses import replace
    spec = replace(EXERCISES["flick"], key="custom_big", name="Big flicks", radius=0.06)
    ctx.playbook.save_scenario(spec)
    ctx.playbook.save_scenario(replace(spec, radius=0.05))  # upsert by name
    got = ctx.playbook.scenarios()
    assert len(got) == 1 and got[0].radius == 0.05


def test_playbooks_sourced_and_valid(ctx):
    from app.maps.knowledge import PLAYBOOK_SECTIONS
    k = ctx.knowledge
    for m in k.maps.values():
        pb = m["playbook"]
        assert pb and pb["comps"], m["id"]
        for comp in pb["comps"]:
            assert comp["source"].startswith("https://")
            assert all(k.agent_by_name(a) for a in comp["agents"])
        for key, _t in PLAYBOOK_SECTIONS:
            for item in pb.get(key, []):
                assert item["source"].startswith("https://") and item["text"]
    assert any("community comps" in s for s in k.search("best comp for Lotus"))


def test_playbook_validation_rejects_bad_comp():
    from app.maps.knowledge import KnowledgeError, validate_playbooks
    agents = {"agents": [{"name": n} for n in ("A", "B", "C", "D", "E")]}
    bad = {"maps": [{"id": "x", "playbook": {"comps": [{"agents": ["A", "B", "C", "D", "Zed"], "source": "s"}]}}]}
    with pytest.raises(KnowledgeError):
        validate_playbooks(bad, agents)


def test_sourced_costs(ctx):
    for a in ctx.knowledge.agents.values():
        for ab in a["abilities"]:
            if ab["cost"] not in (None, "unknown") or ab["ult_points"] not in (None, "unknown"):
                assert ab["cost_source"], (a["name"], ab["name"])
    jett = ctx.knowledge.agent_by_name("Jett")
    assert next(x for x in jett["abilities"] if x["name"] == "Tailwind")["cost"] == 0


def test_agent_schema_matches_supplied_database(ctx):
    k = ctx.knowledge
    raw = k.agents_data["agents"]
    assert len(raw) == 30
    ids = set()
    for a in raw:
        assert a["patch_version_verified"] and a["last_verified_date"] and a["source_url"].startswith("https://")
        for ab in a["abilities"]:
            assert ab["ability_id"] not in ids
            ids.add(ab["ability_id"])
            assert ab["slot_type"] in ("basic", "signature", "ultimate", "passive")
    passives = {a["name"]: [ab["name"] for ab in a["abilities"] if ab["slot"] == "passive"] for a in raw}
    assert passives["Jett"] == ["Drift"] and passives["Viper"] == ["Toxin"] and passives["Gekko"] == ["Globules"]
    astra = {ab["name"] for ab in k.agent_by_name("Astra")["abilities"]}
    assert {"Nebula", "Dissipate", "Astral Form", "Cosmic Divide"} <= astra
    breach = {ab["name"]: ab for ab in k.agent_by_name("Breach")["abilities"]}
    assert breach["Flashpoint"]["can_pass_through_walls"] is True
    assert breach["Fault Line"]["affects_allies"] == "unknown"
    assert "blind" in breach["Flashpoint"]["tactical_tags"]
    assert {e["id"] for e in k.status_effects} >= {"concuss", "suppress", "hinder", "vulnerable"}
    assert [a["name"] for a in k.agent_list("suppress")]  # search covers tags


def test_schema_rejects_bad_flag():
    from app.maps.knowledge import KnowledgeError, normalise_agents
    ab = {f: "x" for f in ("ability_id", "display_name", "slot_type", "description", "tactical_tags",
                          "affects_allies", "affects_enemies", "deployable", "recoverable",
                          "requires_line_of_sight", "can_pass_through_walls", "notes")}
    agent = {"agent_id": "a", "display_name": "A", "role": "Duelist", "abilities": [ab],
             "patch_version_verified": "1", "last_verified_date": "d", "source_url": "u"}
    with pytest.raises(KnowledgeError):
        normalise_agents({"agents": [agent]})
