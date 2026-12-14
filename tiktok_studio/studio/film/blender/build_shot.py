"""Runs inside the Blender venv: shot job JSON -> PNG frames f_0001.png... in the job's directory."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import bpy

SET_KINDS = {"bedroom", "apartment", "corridor", "lab", "control_room", "silo", "street", "town_night", "plain"}


def main(job_path: str) -> None:
    job = json.loads(Path(job_path).read_text())
    out = Path(job_path).parent
    shot = job["shot"]
    film_set = next(s for s in job["sets"] if s["id"] == shot["set"])
    if film_set["kind"] not in SET_KINDS:
        raise ValueError(f"unknown set kind {film_set['kind']}")
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    bpy.ops.mesh.primitive_plane_add(size=20)
    sun = bpy.data.objects.new("key", bpy.data.lights.new("key", "SUN"))
    sun.data.energy = 3.0
    sun.rotation_euler = (0.8, 0.2, 0.5)
    sc.collection.objects.link(sun)
    world = bpy.data.worlds.new("w")
    world.color = (0.25, 0.25, 0.3)
    sc.world = world
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    sc.collection.objects.link(cam)
    cam.location = (0, -10, 4)
    cam.rotation_euler = (1.2, 0, 0)
    sc.camera = cam
    render(sc, job, out)
    (out / "result.json").write_text(json.dumps({"objects": len(sc.objects)}))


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
