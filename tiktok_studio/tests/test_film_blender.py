"""Blender stage tests: run only where the Blender venv exists (STUDIO_BLENDER_PY or <data_dir>/blender-venv)."""
import json
import os
from pathlib import Path

import numpy as np
import pytest
from PIL import Image

from studio.film.blender_env import blender_python, run_shot

from .conftest import make_settings

pytestmark = pytest.mark.skipif(not os.environ.get("STUDIO_BLENDER_PY"), reason="Blender venv not configured")

ROOM = {"id": "room", "kind": "bedroom"}


def job(**kw):
    j = {"shot": {"set": "room", "characters": [], "camera": {"type": "wide", "move": "hold", "subject": ""},
                  "lighting": "warm_interior", "effects": [], "beat": "", "monster": ""},
         "cast": [], "sets": [ROOM], "monsters": [], "faces_dir": "", "frames": 2, "width": 180, "height": 320,
         "seed": 1, "samples": 4}
    j.update(kw)
    return j


@pytest.fixture
def settings(tmp_path):
    return make_settings(tmp_path)


def mean(p: Path) -> float:
    return float(np.asarray(Image.open(p).convert("RGB"), dtype=float).mean())


def test_blender_python_found(settings):
    assert blender_python(settings) is not None


def test_run_shot_renders_frames(settings, tmp_path):
    res = run_shot(settings, job(), tmp_path / "s")
    assert res["ok"], res["error"]
    frames = sorted((tmp_path / "s").glob("f_*.png"))
    assert res["frames"] == 2 and len(frames) == 2
    assert all(mean(f) > 3 for f in frames)
    assert Image.open(frames[0]).size == (180, 320)


def test_bad_set_kind_reports_error(settings, tmp_path):
    res = run_shot(settings, job(sets=[{"id": "room", "kind": "moonbase"}]), tmp_path / "s")
    assert not res["ok"] and res["error"]


def test_timeout_reported(settings, tmp_path):
    res = run_shot(settings, job(), tmp_path / "s", timeout=0.01)
    assert not res["ok"] and "timeout" in res["error"]


MAX = {"name": "Max", "shirt": "#2a5bd7", "hair_style": "spiky", "accessory": "glasses"}


def char_job(tmp_path, action="idle", frames=2, **kw):
    from studio.film.faces import face_set
    from studio.models import CharacterSpec
    faces = tmp_path / "faces"
    face_set(CharacterSpec(**MAX), faces / "Max")
    shot = job()["shot"] | {"characters": [{"name": "Max", "action": action, "expression": "scared", "look_at": ""}],
                            "camera": {"type": "medium", "move": "hold", "subject": "Max"}}
    return job(shot=shot, cast=[MAX], faces_dir=str(faces), frames=frames, **kw)


def test_character_signature_stable_across_runs(settings, tmp_path):
    a = run_shot(settings, char_job(tmp_path), tmp_path / "a")
    b = run_shot(settings, char_job(tmp_path), tmp_path / "b")
    assert a["ok"] and b["ok"], a["error"] or b["error"]
    assert a["signatures"]["Max"] and a["signatures"] == b["signatures"]


def test_walk_moves_between_frames(settings, tmp_path):
    res = run_shot(settings, char_job(tmp_path, "walk", 4), tmp_path / "w")
    assert res["ok"], res["error"]
    f1, f4 = (np.asarray(Image.open(tmp_path / "w" / f"f_000{i}.png").convert("L"), dtype=float) for i in (1, 4))
    assert np.abs(f1 - f4).mean() > 0.5


SHOT_TYPES = ["wide", "medium", "close", "extreme_close", "over_shoulder", "low_angle", "aerial", "pov", "insert"]
PRESETS = ["night_blue", "warm_interior", "lab_white", "alarm_red", "golden_hour", "horror_dark", "portal_glow"]
EFFECTS = ["fog", "light_pillars", "portal", "glowing_eyes", "sparks", "smoke", "explosion", "shake", "aura", "energy_beam"]


def cam_job(tmp_path, **shot):
    j = char_job(tmp_path, frames=1)
    j["shot"] = j["shot"] | shot
    return j


@pytest.mark.parametrize("kind", SHOT_TYPES)
def test_every_shot_type_renders(settings, tmp_path, kind):
    res = run_shot(settings, cam_job(tmp_path, camera={"type": kind, "move": "hold", "subject": "Max"}), tmp_path / kind)
    assert res["ok"], res["error"]
    assert mean(tmp_path / kind / "f_0001.png") > 3


def test_close_keeps_face_out_of_subtitle_band(settings, tmp_path):
    res = run_shot(settings, cam_job(tmp_path, camera={"type": "close", "move": "hold", "subject": "Max"}), tmp_path / "c")
    assert res["ok"], res["error"]
    assert not (0.50 <= res["face_y"] <= 0.66), res["face_y"]


def test_push_in_moves_camera(settings, tmp_path):
    j = char_job(tmp_path, frames=4)
    j["shot"]["camera"] = {"type": "medium", "move": "push_in", "subject": "Max"}
    res = run_shot(settings, j, tmp_path / "p")
    assert res["ok"], res["error"]
    f1, f4 = (np.asarray(Image.open(tmp_path / "p" / f"f_000{i}.png").convert("L"), dtype=float) for i in (1, 4))
    assert np.abs(f1 - f4).mean() > 0.5


def test_lighting_presets_change_the_image(settings, tmp_path):
    colours = {}
    for p in PRESETS:
        res = run_shot(settings, cam_job(tmp_path, lighting=p), tmp_path / p)
        assert res["ok"], res["error"]
        colours[p] = np.asarray(Image.open(tmp_path / p / "f_0001.png").convert("RGB"), dtype=float).mean(axis=(0, 1))
    for p in PRESETS:
        if p != "lab_white":
            assert np.abs(colours[p] - colours["lab_white"]).max() > 4, p


def test_every_effect_renders(settings, tmp_path):
    res = run_shot(settings, cam_job(tmp_path, effects=EFFECTS), tmp_path / "fx")
    assert res["ok"], res["error"]


SET_KINDS = ["bedroom", "apartment", "corridor", "lab", "control_room", "silo", "street", "town_night", "plain"]


@pytest.mark.parametrize("kind", SET_KINDS)
def test_every_set_kind_builds(settings, tmp_path, kind):
    j = job(sets=[{"id": "room", "kind": kind, "props": []}], frames=1)
    j["shot"]["camera"] = {"type": "wide", "move": "hold", "subject": ""}
    res = run_shot(settings, j, tmp_path / kind)
    assert res["ok"], res["error"]
    assert res["objects"] >= 10, res["objects"]
    assert mean(tmp_path / kind / "f_0001.png") > 3


@pytest.mark.parametrize("kind", ["giant", "crawler", "shadow", "eyes"])
def test_every_monster_glows(settings, tmp_path, kind):
    j = job(sets=[{"id": "room", "kind": "plain"}], monsters=[{"id": "m", "kind": kind, "color": "#2a2420", "glow": "#ffb020", "scale": 1.0}],
            frames=1)
    j["shot"] |= {"monster": "m", "camera": {"type": "low_angle", "move": "hold", "subject": "m"}, "lighting": "horror_dark"}
    res = run_shot(settings, j, tmp_path / kind)
    assert res["ok"], res["error"]
    a = np.asarray(Image.open(tmp_path / kind / "f_0001.png").convert("RGB"), dtype=float)
    glowing = (a[..., 0] > 200) & (a[..., 0] > a[..., 2])  # AgX turns emissive cores near-white; warm fringe stays
    assert glowing.sum() > 20, glowing.sum()


def dark_fraction(p: Path) -> float:
    """Share of pixels below ffmpeg blackdetect's pix_th=0.05 luma (QA flags a frame at >= 0.98)."""
    luma = np.asarray(Image.open(p).convert("L"), dtype=float) / 255
    return float((luma < 0.05).mean())


@pytest.mark.parametrize("kind", ["bedroom", "silo", "corridor", "lab"])
@pytest.mark.parametrize("preset", ["night_blue", "warm_interior", "lab_white", "alarm_red", "golden_hour",
                                    "horror_dark", "portal_glow"])
def test_every_preset_reads_in_enclosed_sets(settings, tmp_path, preset, kind):
    j = char_job(tmp_path, frames=1, sets=[{"id": "room", "kind": kind}])
    j["shot"]["lighting"] = preset
    res = run_shot(settings, j, tmp_path / "p")
    assert res["ok"], res["error"]
    assert dark_fraction(next((tmp_path / "p").glob("f_*.png"))) < 0.9


@pytest.mark.parametrize("cam", ["aerial", "wide"])
def test_silo_floor_visible_from_above(settings, tmp_path, cam):
    """Silo ring decks are walkways round the wall, not solid floors that hide the hatch and block the key light."""
    j = char_job(tmp_path, frames=1, sets=[{"id": "room", "kind": "silo"}])
    j["shot"] |= {"lighting": "night_blue", "camera": {"type": cam, "move": "hold", "subject": "Max"}}
    res = run_shot(settings, j, tmp_path / "a")
    assert res["ok"], res["error"]
    assert dark_fraction(next((tmp_path / "a").glob("f_*.png"))) < 0.9


@pytest.mark.parametrize("cam", ["over_shoulder", "close", "wide"])
def test_horror_dark_corridor_reads(settings, tmp_path, cam):
    j = char_job(tmp_path, frames=1, sets=[{"id": "room", "kind": "corridor"}])
    j["shot"] |= {"lighting": "horror_dark", "camera": {"type": cam, "move": "hold", "subject": "Max"}}
    res = run_shot(settings, j, tmp_path / "c")
    assert res["ok"], res["error"]
    assert dark_fraction(next((tmp_path / "c").glob("f_*.png"))) < 0.9


def test_lights_reach_inside_corridor_ceiling(settings, tmp_path):
    """Subject-aimed lights sit above a 3.2 m ceiling and outside 4.5 m walls; set shells must not block them."""
    j = char_job(tmp_path, frames=3, sets=[{"id": "room", "kind": "corridor", "props": ["door"]}])
    j["shot"] |= {"lighting": "horror_dark", "camera": {"type": "over_shoulder", "move": "push_in", "subject": "door"}}
    res = run_shot(settings, j, tmp_path / "d")
    assert res["ok"], res["error"]
    assert dark_fraction(sorted((tmp_path / "d").glob("f_*.png"))[-1]) < 0.8


GIANT = {"id": "dozer", "kind": "giant", "color": "#4a5a3a", "glow": "#9fe8ff", "scale": 1.0}


@pytest.mark.parametrize("cam", ["close", "medium"])
def test_giant_framed_like_a_character(settings, tmp_path, cam):
    """Shot distances scale with subject size: a giant close-up shows its head, not a wall of body."""
    c = char_job(tmp_path, frames=1)
    c["shot"]["camera"] = {"type": cam, "move": "hold", "subject": "Max"}
    g = job(frames=1, monsters=[GIANT])
    g["shot"] |= {"monster": "dozer", "camera": {"type": cam, "move": "hold", "subject": "dozer"}}
    rc, rg = run_shot(settings, c, tmp_path / "c"), run_shot(settings, g, tmp_path / "g")
    assert rc["ok"] and rg["ok"], rc["error"] or rg["error"]
    rc, rg = (json.loads((tmp_path / d / "result.json").read_text()) for d in ("c", "g"))
    assert 0.5 < rg["head_h"] / rc["head_h"] < 2.0, (rc, rg)
    assert 0.1 < rg["head_y"] < 0.9, rg  # head is in frame, not just the right size


def test_aerial_giant_reads_at_night(settings, tmp_path):
    """An aerial pull-out on a giant keeps it a clear figure in the lit street, not a speck in a dark town."""
    g = job(frames=2, monsters=[GIANT], sets=[{"id": "town", "kind": "town_night"}])
    g["shot"] |= {"set": "town", "lighting": "night_blue", "monster": "dozer",
                  "camera": {"type": "aerial", "move": "pull_out", "subject": "dozer"}}
    r = run_shot(settings, g, tmp_path / "g")
    assert r["ok"], r["error"]
    res = json.loads((tmp_path / "g" / "result.json").read_text())
    assert res["head_h"] > 0.08, res
    assert dark_fraction(sorted((tmp_path / "g").glob("f_*.png"))[-1]) < 0.6


def test_aerial_without_subject_establishes_the_town(settings, tmp_path):
    """The opening aerial shows the town's lit houses up the street, not just the road under the camera."""
    j = job(frames=1, sets=[{"id": "town", "kind": "town_night"}])
    j["shot"] |= {"set": "town", "lighting": "night_blue", "camera": {"type": "aerial", "move": "hold", "subject": ""}}
    r = run_shot(settings, j, tmp_path / "t")
    assert r["ok"], r["error"]
    luma = np.asarray(Image.open(sorted((tmp_path / "t").glob("f_*.png"))[-1]).convert("L"), dtype=float) / 255
    assert luma[: luma.shape[0] // 5].mean() < 0.2, luma[: luma.shape[0] // 5].mean()  # sky and far houses, not road
    assert (luma > 0.7).mean() > 0.003  # lit windows and lamps
    assert dark_fraction(sorted((tmp_path / "t").glob("f_*.png"))[-1]) < 0.6


def test_insert_shows_the_top_of_a_prop(settings, tmp_path):
    """An insert on a console looks down at its lit buttons, not at its blank front panel."""
    j = job(frames=1, sets=[{"id": "ctrl", "kind": "control_room", "props": ["console"]}])
    j["shot"] |= {"set": "ctrl", "lighting": "alarm_red", "camera": {"type": "insert", "move": "push_in", "subject": "console"}}
    r = run_shot(settings, j, tmp_path / "i")
    assert r["ok"], r["error"]
    luma = np.asarray(Image.open(sorted((tmp_path / "i").glob("f_*.png"))[-1]).convert("L"), dtype=float) / 255
    low = luma[luma.shape[0] * 2 // 5:]
    assert low.std() > 0.08, low.std()  # a flat front panel fills the frame at ~0.01-0.04


YOU = {"name": "You", "skin": "#EEEEEE", "shirt": "#EEEEEE", "pants": "#EEEEEE", "shoes": "#EEEEEE", "hair_style": "bald"}


def test_toon_shot_has_ink_outlines(settings, tmp_path):
    j = job(style="toon", width=640, height=360, sets=[{"id": "room", "kind": "street"}], cast=[YOU, MAX],
            shot={"set": "room", "characters": [{"name": "You", "action": "walk", "expression": "shocked", "look_at": ""},
                                                {"name": "Max", "action": "talk", "expression": "happy", "look_at": "You"}],
                  "camera": {"type": "medium", "move": "hold", "subject": "You"}, "lighting": "golden_hour",
                  "effects": [], "beat": "", "monster": ""})
    res = run_shot(settings, j, tmp_path / "s")
    assert res["ok"], res["error"]
    img = np.asarray(Image.open(tmp_path / "s" / "f_0001.png").convert("RGB")).astype(int)
    ink = (img.max(axis=-1) < 40).mean()  # asphalt sits near 60
    assert 0.0025 < ink < 0.25, ink  # outlines drawn, view not swamped
    assert set(res["signatures"]) == {"You", "Max"}


def test_landscape_close_frames_the_head_like_portrait(settings, tmp_path):
    shot = {"set": "room", "characters": [{"name": "You", "action": "idle", "expression": "neutral", "look_at": ""}],
            "camera": {"type": "close", "move": "hold", "subject": "You"}, "lighting": "warm_interior",
            "effects": [], "beat": "", "monster": ""}
    rp = run_shot(settings, job(cast=[YOU], shot=shot, width=180, height=320), tmp_path / "p")
    rl = run_shot(settings, job(cast=[YOU], shot=shot, width=320, height=180, style="toon"), tmp_path / "l")
    assert rp["ok"] and rl["ok"], (rp["error"], rl["error"])
    assert 0.7 < rl["head_h"] / rp["head_h"] < 1.4, (rp, rl)  # 16:9 must not crop to the chest
    assert 0.1 < rl["head_y"] < 0.9, rl


def _bpy(code: str) -> dict:
    """Run a snippet in the Blender venv; it prints one JSON line."""
    import subprocess
    import sys
    pre = ("import sys, json; sys.path.insert(0, %r)\nimport bpy\nbpy.ops.wm.read_factory_settings(use_empty=True)\n"
           % str(Path(__file__).resolve().parents[1]))
    r = subprocess.run([os.environ["STUDIO_BLENDER_PY"], "-c", pre + code], capture_output=True, text=True, timeout=300)
    assert r.returncode == 0, r.stderr[-2000:]
    return json.loads(r.stdout.strip().splitlines()[-1])


def test_toon_body_is_one_skinned_mesh_that_bends_with_the_rig():
    out = _bpy("""
from mathutils import Vector
from studio.film.blender import toon
root, parts, face = toon.build_character({"name": "A"})
dg = bpy.context.evaluated_depsgraph_get()
body = bpy.data.objects["A.body"]
def reach():
    bpy.context.view_layer.update()
    me = body.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
    x = max((body.matrix_world @ v.co).x for v in me.vertices)
    body.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh_clear()
    return x
rest = reach()
parts["armL"].rotation_euler.y = -1.4  # raise the left (+x) arm out sideways
raised = reach()
meshes = [o.name for o in root.children_recursive if o.type == "MESH" and any(k in o.name for k in ("leg", "arm", "sleeve", "thigh", "hand", "shoulder", "hips"))]
print(json.dumps({"groups": sorted(g.name for g in body.vertex_groups), "rest": rest, "raised": raised, "loose": meshes}))
""")
    assert {"torso", "armL", "foreL", "armR", "foreR", "legL", "shinL", "legR", "shinR"} <= set(out["groups"])
    assert out["loose"] == []  # limbs are part of the one body mesh, not separate pieces
    assert out["raised"] > out["rest"] + 0.3, out  # the skin follows the arm pivot out to the side


def test_toon_animation_bends_knees_breathes_and_talks():
    out = _bpy("""
from studio.film.blender import toon
res = {}
for action in ("walk", "idle", "talk"):
    root, parts, face = toon.build_character({"name": action})
    toon.animate(root, parts, action, 12)
    toon.set_expression(face, "neutral", 12, talking=action == "talk")
    sc = bpy.context.scene
    vals = []
    for f in range(1, 13):
        sc.frame_set(f)
        vals.append((parts["shinL"].rotation_euler.x, parts["torso"].scale.z, face["mouth"].scale.z))
    res[action] = [max(v[i] for v in vals) - min(v[i] for v in vals) for i in range(3)]
print(json.dumps(res))
""")
    assert out["walk"][0] > 0.3  # knees bend through the stride
    assert out["idle"][1] > 0.01  # breathing
    assert out["talk"][2] > 0.005  # mouth flaps


def test_toon_face_has_mouth_and_brows_that_follow_expression():
    out = _bpy("""
from studio.film.blender import toon
root, parts, face = toon.build_character({"name": "A"})
toon.set_expression(face, "shocked", 2)
open_z = bpy.data.objects["A.mouth"].scale.z
root2, parts2, face2 = toon.build_character({"name": "B"})
toon.set_expression(face2, "neutral", 2)
print(json.dumps({"names": sorted(o.name for o in bpy.data.objects if o.name.startswith("A.")),
                  "open": open_z, "closed": bpy.data.objects["B.mouth"].scale.z}))
""")
    assert {"A.mouth", "A.browL", "A.browR"} <= set(out["names"])
    assert out["open"] > out["closed"] * 1.5  # a shocked mouth drops open


def test_rooms_have_ceilings_hidden_only_from_cameras_above():
    out = _bpy("""
from studio.film.blender import camera, sets
sets.build_set({"id": "r", "kind": "bedroom"}, 1)
sc = bpy.context.scene
res = {}
for kind in ("medium", "aerial"):
    cam = camera.place_camera(sc, {"type": kind, "move": "hold"}, None, [], 2)
    camera.hide_ceilings_below(sc, cam)
    res[kind] = bpy.data.objects["bedroom.ceiling"].hide_render
    bpy.data.objects["bedroom.ceiling"].hide_render = False
print(json.dumps(res))
""")
    assert out == {"medium": False, "aerial": True}


def test_outdoor_sets_have_trees_and_clouds_and_night_has_a_moon():
    out = _bpy("""
from studio.film.blender import sets
sets.build_set({"id": "t", "kind": "town_night"}, 1)
names = [o.name for o in bpy.data.objects]
print(json.dumps({k: sum(n.startswith(k) for n in names) for k in ("tree", "cloud", "moon")}))
""")
    assert out["tree"] >= 4 and out["cloud"] >= 3 and out["moon"] >= 1


def test_typing_character_gets_a_desk():
    out = _bpy("""
from studio.film.blender import build_shot
job = {"cast": [{"name": "A"}], "faces_dir": "", "seed": 1, "style": "toon"}
shot = {"characters": [{"name": "A", "action": "type", "expression": "neutral", "look_at": ""}],
        "camera": {"type": "medium", "subject": "A"}}
build_shot.place_characters(job, shot, 2)
print(json.dumps({"desk": any(o.name.startswith("A.desk") for o in bpy.data.objects)}))
""")
    assert out["desk"]


def test_sad_brows_raise_their_inner_ends():
    out = _bpy("""
from studio.film.blender import toon
root, parts, face = toon.build_character({"name": "A"})
toon.set_expression(face, "sad", 2)
bpy.context.view_layer.update()
res = {}
for b in face["brows"]:
    zs = sorted((b.matrix_world @ v.co for v in b.data.vertices), key=lambda p: abs(p.x))
    res[b.name] = zs[0].z - zs[-1].z  # inner end height minus outer end height
print(json.dumps(res))
""")
    assert all(v > 0.005 for v in out.values()), out


def test_every_film_set_has_background_detail():
    out = _bpy("""
import random
from studio.film.blender import sets
found = {}
for kind in ("bedroom", "apartment", "corridor", "lab", "street", "town_night", "plain"):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sets.SETS[kind]({"id": kind}, random.Random(1))
    found[kind] = sorted(o.name for o in bpy.data.objects if o.parent is None)
print(json.dumps(found))
""")
    want = {"bedroom": ["bedroom.shelf", "bedroom.frame0", "bedroom.clock", "bedroom.plant"],
            "apartment": ["apt.shelf", "apt.fridge", "apt.table", "apt.plant", "apt.frame0", "apt.clock"],
            "corridor": ["cor.exit", "cor.extinguisher0", "cor.bench", "cor.board0"],
            "lab": ["lab.board", "lab.clock", "lab.cot", "lab.iv", "lab.shelf"],
            "street": ["street.car0", "street.hydrant", "street.bench", "street.mailbox0", "street.fence0", "street.bush0"],
            "town_night": ["street.car0", "street.hydrant"],
            "plain": ["plain.mountain0", "plain.bush0"]}
    for kind, names in want.items():
        assert set(names) <= set(out[kind]), (kind, set(names) - set(out[kind]))


def test_toon_body_has_no_ink_shards_inside_its_silhouette(settings, tmp_path):
    """Outline slivers must not show through creases: a plain-coloured body is clean inside its outline."""
    from PIL import ImageFilter
    pink = {"name": "Pink", "skin": "#DD33DD", "shirt": "#DD33DD", "pants": "#DD33DD", "shoes": "#DD33DD",
            "hair_style": "bald"}
    shot = {"set": "room", "characters": [{"name": "Pink", "action": "idle", "expression": "neutral", "look_at": ""}],
            "camera": {"type": "medium", "move": "hold", "subject": "Pink"}, "lighting": "lab_white",
            "effects": [], "beat": "", "monster": ""}
    res = run_shot(settings, job(cast=[pink], shot=shot, sets=[{"id": "room", "kind": "plain"}], width=640, height=360,
                                 style="toon"), tmp_path / "s")
    assert res["ok"], res["error"]
    img = np.asarray(Image.open(tmp_path / "s" / "f_0002.png").convert("RGB")).astype(int)
    r, g, b = img[..., 0], img[..., 1], img[..., 2]
    body = Image.fromarray((((r > g + 60) & (b > g + 60)) * 255).astype(np.uint8))  # the magenta character
    body = body.filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.MinFilter(5))  # close over thin dark slivers
    inner = np.asarray(body.filter(ImageFilter.MinFilter(7))) > 0  # skip the outline itself
    rows = np.where(inner.any(axis=1))[0]
    h = rows[-1] - rows[0]
    inner[: rows[0] + int(h * 0.25)] = False  # skip the face
    inner[rows[0] + int(h * 0.6):] = False  # and the legs, whose gap is a real outline
    dark = (img.max(axis=-1) < 150) & inner  # ink slivers and a dark belt band both count
    assert dark.sum() < 60, dark.sum()


def test_toon_busy_sets_get_background_extras(settings, tmp_path):
    shot = {"set": "st", "characters": [{"name": "You", "action": "idle", "expression": "neutral", "look_at": ""}],
            "camera": {"type": "wide", "move": "hold", "subject": "You"}, "lighting": "golden_hour",
            "effects": [], "beat": "", "monster": ""}
    res = run_shot(settings, job(cast=[YOU], shot=shot, sets=[{"id": "st", "kind": "street"}], width=320, height=180,
                                 style="toon"), tmp_path / "s")
    assert res["ok"], res["error"]
    assert res["extras"] >= 2  # people on the pavement, not a ghost town
    assert set(res["signatures"]) == {"You"}  # extras are scenery, not cast


def test_toon_superpower_actions_fly_and_power():
    out = _bpy("""
from studio.film.blender import toon
sc = bpy.context.scene
res = {}
for action in ("fly", "power"):
    root, parts, face = toon.build_character({"name": action})
    toon.animate(root, parts, action, 12)
    sc.frame_set(6)
    res[action] = {"z": root.matrix_world.translation.z, "armL": parts["armL"].rotation_euler.x,
                   "armR": parts["armR"].rotation_euler.x}
print(json.dumps(res))
""")
    assert out["fly"]["z"] > 0.8  # off the ground
    assert out["fly"]["armR"] < -2.5  # one fist up, hero style
    assert out["power"]["armL"] < -1.2 and out["power"]["armR"] < -1.2  # both hands thrust forward


def test_superpower_effects_add_glow_objects():
    out = _bpy("""
from mathutils import Vector
from studio.film.blender import effects
sc = bpy.context.scene
for fx in ("aura", "energy_beam"):
    effects.add_effect(sc, fx, 8, Vector((0, 0, 0)))
print(json.dumps(sorted(o.name.split(".")[0].rstrip("0123456789") for o in bpy.data.objects)))
""")
    assert "aura" in out and "beam" in out
