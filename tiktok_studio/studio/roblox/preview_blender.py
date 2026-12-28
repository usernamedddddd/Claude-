"""Runs in the blender venv: draws frames.json (see preview.py) as flat previews."""
import json
import math
import sys
from pathlib import Path

import bpy  # first: it brings bmesh and mathutils
import bmesh
from mathutils import Matrix

out = Path(sys.argv[1])
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = "BLENDER_WORKBENCH"
sc.render.resolution_x, sc.render.resolution_y = 405, 720
sc.display.shading.light, sc.display.shading.color_type = "STUDIO", "OBJECT"
sc.view_settings.view_transform = "Standard"
sc.world = bpy.data.worlds.new("w")
sc.world.color = (0.01, 0.012, 0.04)
sc.display.shading.background_type = "WORLD"
meshes = []
for k in range(3):
    m, b = bpy.data.meshes.new(str(k)), bmesh.new()
    if k == 0:
        bmesh.ops.create_cube(b, size=1)
    elif k == 1:
        bmesh.ops.create_uvsphere(b, u_segments=32, v_segments=20, radius=0.5)
    else:
        bmesh.ops.create_cone(b, segments=28, radius1=0.5, radius2=0.5, depth=1, cap_ends=True, matrix=Matrix.Rotation(math.pi / 2, 4, "Y"))
    b.to_mesh(m)
    meshes.append(m)
UP = Matrix.Rotation(math.pi / 2, 4, "X")  # Roblox is Y up


def mat(c):
    return UP @ Matrix(((c[3], c[4], c[5], c[0]), (c[6], c[7], c[8], c[1]), (c[9], c[10], c[11], c[2]), (0, 0, 0, 1)))


cam = bpy.data.objects.new("c", bpy.data.cameras.new("c"))
cam.data.sensor_fit, cam.data.clip_end = "VERTICAL", 2000
sc.collection.objects.link(cam)
sc.camera = cam
for i, f in enumerate(json.loads((out / "frames.json").read_text())):
    objs = []
    for p in f["parts"]:
        o = bpy.data.objects.new("p", meshes[int(p[18])])
        o.matrix_world = mat(p) @ Matrix.Diagonal((*p[12:15], 1))
        o.color = (*[x ** 2.2 for x in p[15:18]], 1)
        sc.collection.objects.link(o)
        objs.append(o)
    cam.matrix_world, cam.data.angle = mat(f["cam"]), math.radians(f["fov"])
    sc.render.filepath = str(out / f"p_{i:03d}.png")
    bpy.ops.render.render(write_still=True)
    for o in objs:
        bpy.data.objects.remove(o)
