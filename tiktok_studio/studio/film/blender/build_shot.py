"""Runs inside the Blender venv: shot job JSON -> PNG frames f_0001.png... in the job's directory."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import bpy

from . import rig

SET_KINDS = {"bedroom", "apartment", "corridor", "lab", "control_room", "silo", "street", "town_night", "plain"}
SPACING = 2.2


def main(job_path: str) -> None:
    job = json.loads(Path(job_path).read_text())
    out = Path(job_path).parent
    shot = job["shot"]
    film_set = next(s for s in job["sets"] if s["id"] == shot["set"])
    if film_set["kind"] not in SET_KINDS:
        raise ValueError(f"unknown set kind {film_set['kind']}")
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    frames = job["frames"]
    build_set(film_set, job["seed"])
    actors = place_characters(job, shot, frames)
    subject = actors.get(shot["camera"].get("subject")) or (next(iter(actors.values())) if actors else None)
    place_camera(sc, shot["camera"], subject)
    light(sc, shot["lighting"])
    render(sc, job, out)
    (out / "result.json").write_text(json.dumps({
        "objects": len(sc.objects),
        "signatures": {name: rig.mesh_signature(root) for name, root in actors.items()},
    }))


def build_set(film_set: dict, seed: int) -> None:
    bpy.ops.mesh.primitive_plane_add(size=30)
    bpy.context.object.data.materials.append(rig.solid("floor", "#6b5a4a"))


def place_characters(job: dict, shot: dict, frames: int) -> dict:
    cast = {c["name"]: c for c in job["cast"]}
    actors = {}
    n = len(shot["characters"])
    for i, cs in enumerate(shot["characters"]):
        spec = cast[cs["name"]]
        fdir = Path(job["faces_dir"]) / rig.safe(spec["name"])
        faces = {p.stem: str(p) for p in sorted(fdir.glob("*.png"))}
        root, parts, face_obj = rig.build_character(spec, faces, job["seed"])
        x = (i - (n - 1) / 2) * SPACING
        root.location = (x, 0, 0)
        path = None
        if cs["action"] in ("walk", "run"):
            d = 0.9 if cs["action"] == "walk" else 1.8
            path = ((x - d, 0, 0), (x + d, 0, 0))
        rig.animate(root, parts, cs["action"], frames, path)
        if face_obj:
            expr = cs["expression"] if cs["expression"] in face_obj else "neutral"
            rig.set_expression(face_obj, expr, frames, cs["action"] == "talk")
        actors[spec["name"]] = root
    return actors


def place_camera(sc, cam_spec: dict, subject) -> None:
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    sc.collection.objects.link(cam)
    target = bpy.data.objects.new("cam_target", None)
    sc.collection.objects.link(target)
    sx, sy = (subject.location.x, subject.location.y) if subject else (0, 0)
    target.location = (sx, sy, 1.6)
    cam.location = (sx + 1.5, sy - 8, 3.0)
    tr = cam.constraints.new("TRACK_TO")
    tr.target = target
    sc.camera = cam


def light(sc, preset: str) -> None:
    sun = bpy.data.objects.new("key", bpy.data.lights.new("key", "SUN"))
    sun.data.energy = 3.0
    sun.rotation_euler = (0.8, 0.2, 0.5)
    sc.collection.objects.link(sun)
    world = bpy.data.worlds.new("w")
    world.color = (0.25, 0.25, 0.3)
    sc.world = world


def render(sc, job, out: Path) -> None:
    r = sc.render
    r.engine = "BLENDER_EEVEE"
    r.resolution_x, r.resolution_y, r.resolution_percentage = job["width"], job["height"], 100
    r.fps = 15
    sc.eevee.taa_render_samples = job.get("samples", 16)
    sc.frame_start, sc.frame_end = 1, job["frames"]
    r.image_settings.file_format = "PNG"
    r.filepath = str(out / "f_####")
    bpy.ops.render.render(animation=True)


if __name__ == "__main__":
    main(sys.argv[1])
