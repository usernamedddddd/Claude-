"""Runs inside the Blender venv: shot job JSON -> PNG frames f_0001.png... in the job's directory."""
from __future__ import annotations

import json
import math
import random
import sys
from pathlib import Path

import bpy

from mathutils import Vector

from . import camera, effects, lighting, lowpoly, monsters, props, rig, sets, toon

SET_KINDS = {"bedroom", "apartment", "corridor", "lab", "control_room", "silo", "street", "town_night", "plain"}
SPACING = 2.2
BED = (-2.2, 0.75, 0.85)  # feet of someone asleep on the bedroom set's bed, head on the pillow


def main(job_path: str) -> None:
    job = json.loads(Path(job_path).read_text())
    out = Path(job_path).parent
    shot = job["shot"]
    film_set = next(s for s in job["sets"] if s["id"] == shot["set"])
    if film_set["kind"] not in SET_KINDS:
        raise ValueError(f"unknown set kind {film_set['kind']}")
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.resolution_x, sc.render.resolution_y = job["width"], job["height"]  # the camera frames by aspect
    frames = job["frames"]
    toon.LOWPOLY = job.get("style") == "lowpoly"
    named = sets.build_set(film_set, job["seed"])
    actors = place_characters(job, shot, frames)
    extras = add_extras(film_set["kind"], job, frames) if job.get("style") in ("toon", "lowpoly") else 0
    if shot.get("monster"):
        spec = next(m for m in job["monsters"] if m["id"] == shot["monster"])
        mon = monsters.build_monster(spec, job["seed"])
        mon.location = (0, 7, 0) if actors else (0, 0, 0)
        named[spec["id"]] = mon
    things = {**named, **actors}
    subject = things.get(shot["camera"].get("subject")) or (next(iter(actors.values())) if actors else None)
    others = [a for a in actors.values() if a is not subject and not a.get("behind")]
    focus = subject.location.copy() if subject is not None else Vector((0, 0, 0))
    lighting.apply_lighting(sc, shot["lighting"], focus)
    cam = camera.place_camera(sc, shot["camera"], subject, others, frames, job["seed"])
    camera.hide_ceilings_below(sc, cam)
    for fx in shot.get("effects", []):
        effects.add_effect(sc, fx, frames, focus, job["seed"], cam)
    if job.get("style") == "toon":
        toon.toonify(sc, shot["lighting"])
    elif job.get("style") == "lowpoly":
        lowpoly.restyle(sc, shot["lighting"])
    face_y = camera.face_y(sc, cam, subject)
    render(sc, job, out)
    (out / "result.json").write_text(json.dumps({
        "objects": len(sc.objects),
        "face_y": face_y,
        **dict(zip(("head_h", "head_y"), camera.head_frame(sc, cam, subject))),
        "signatures": {name: rig.mesh_signature(root) for name, root in actors.items()},
        "extras": extras,
    }))


def place_characters(job: dict, shot: dict, frames: int) -> dict:
    cast = {c["name"]: c for c in job["cast"]}
    actors = {}
    n = sum(not c.get("behind") for c in shot["characters"])
    in_bed = {s["id"] for s in job["sets"] if s["kind"] == "bedroom"} if n == 1 else set()  # the bed holds one
    for i, cs in enumerate(shot["characters"]):
        spec = cast[cs["name"]]
        if job.get("style") in ("toon", "lowpoly"):
            root, parts, face = toon.build_character(spec, job["seed"])
            toon.set_expression(face, cs["expression"], frames, i * 17, talking=cs["action"] == "talk")
            face_obj = None
        else:
            fdir = Path(job["faces_dir"]) / rig.safe(spec["name"])
            faces = {p.stem: str(p) for p in sorted(fdir.glob("*.png"))}
            root, parts, face_obj = rig.build_character(spec, faces, job["seed"])
        x = (i - (n - 1) / 2) * (1.5 if toon.LOWPOLY else SPACING)  # a tall frame is narrow: stand closer
        root.location = (x, 0, 0)
        if cs.get("behind"):
            root.location, root["behind"] = (0.95, 3.0, 0), True
        if cs["action"] == "sleep" and shot["set"] in in_bed:
            root.location, root["lying"] = BED, True
        path = None
        if cs["action"] in ("walk", "run"):
            d = 0.9 if cs["action"] == "walk" else 1.8
            path = ((x - d, 0, 0), (x + d, 0, 0))
        (toon.animate if job.get("style") in ("toon", "lowpoly") else rig.animate)(root, parts, cs["action"], frames, path)
        if cs["action"] == "type":  # something to type on, or the hands work at thin air
            props.laptop_desk(f"{rig.safe(spec['name'])}.desk", (x, -0.75, 0))
        if face_obj:
            expr = cs["expression"] if cs["expression"] in face_obj else "neutral"
            rig.set_expression(face_obj, expr, frames, cs["action"] == "talk")
        actors[spec["name"]] = root
    for cs in shot["characters"]:
        tgt = cs.get("look_at") or ""
        if tgt in actors and cs["action"] not in ("walk", "run", "sleep", "fall", "carried"):
            face_toward(actors[cs["name"]], actors[tgt].location)
    sub = shot["camera"].get("subject")
    if shot["camera"].get("type") == "over_shoulder" and sub in actors and len(actors) > 1:
        other = next(a for n, a in actors.items() if n != sub)
        face_toward(actors[sub], other.location, 0.5)
        face_toward(other, actors[sub].location)
    return actors


# Background people per set kind: (x, y, action, travel along y). They stay behind the cast at y >= 2.
EXTRAS = {
    "street": [(5.6, 5.0, "walk", 3.0), (-5.6, 16.0, "walk", -3.0), (-6.3, 10.0, "idle", 0.0)],
    "town_night": [(5.6, 6.0, "walk", 3.0), (-6.0, 12.0, "idle", 0.0)],
    "lab": [(2.7, 2.2, "idle", 0.0), (-1.6, 4.4, "walk", -2.0)],
}
SKINS = ("#F2C7A5", "#D9A27E", "#A86F4C", "#7A4A2E", "#F5D6C0")
SHIRTS = ("#D9534F", "#5BC0DE", "#F0AD4E", "#5CB85C", "#9B59B6", "#34495E", "#E67E22", "#1ABC9C")
HAIR = ("#2B1B17", "#6B4226", "#C9A05A", "#111111", "#8C8C8C")


def add_extras(kind: str, job: dict, frames: int) -> int:
    """Seeded passers-by so busy places don't look empty; returns how many."""
    rnd = random.Random(f"{job['seed']}:{kind}:extras")
    lab = kind == "lab"
    for i, (x, y, action, dy) in enumerate(EXTRAS.get(kind, [])):
        spec = {"name": f"extra{i}", "skin": rnd.choice(SKINS), "shirt": rnd.choice(SHIRTS),
                "pants": rnd.choice(("#2F3A4A", "#3B3B3B", "#4A5D7A", "#6B5B45")), "hair": rnd.choice(HAIR),
                "hair_style": rnd.choice(("short", "long", "bun", "curly", "spiky", "bald")),
                "accessory": "lab_coat" if lab else ""}
        root, parts, face = toon.build_character(spec, job["seed"] + i)
        root.location = (x, y, 0)
        toon.set_expression(face, "neutral", frames, i * 7)
        path = ((x, y, 0), (x, y + dy, 0)) if dy else None
        toon.animate(root, parts, action, frames, path)
        if not path:
            root.rotation_euler.z = rnd.uniform(-0.6, 0.6)
    return len(EXTRAS.get(kind, []))


def face_toward(root, point, amount: float = 1.0) -> None:
    """Characters face -Y at rotation 0; turn toward point (amount < 1 keeps some of the face to camera)."""
    d = point - root.location
    if d.xy.length > 0.01:
        root.rotation_euler.z = math.atan2(d.x, -d.y) * amount


def render(sc, job, out: Path) -> None:
    r = sc.render
    if job.get("style") != "lowpoly":
        r.engine = "BLENDER_EEVEE"
    r.resolution_x, r.resolution_y, r.resolution_percentage = job["width"], job["height"], 100
    r.fps = 15
    sc.eevee.taa_render_samples = job.get("samples", 8)
    sc.frame_start, sc.frame_end = 1, job["frames"]
    if job.get("only"):  # preview: a single frame of the shot
        sc.frame_start = sc.frame_end = job["only"]
    r.image_settings.file_format = "PNG"
    if job.get("sub", 1) > 1 and not job.get("only"):  # in-between frames, interpolated from the 15 fps keys
        for i in range(job["frames"] * job["sub"]):
            sc.frame_set(1 + i // job["sub"], subframe=i % job["sub"] / job["sub"])
            r.filepath = str(out / f"f_{i + 1:04d}")
            bpy.ops.render.render(write_still=True)
        return
    r.filepath = str(out / "f_####")
    bpy.ops.render.render(animation=True)


if __name__ == "__main__":
    main(sys.argv[1])
