"""Lighting presets (inside bpy): key/fill/rim lights aimed at the subject, world colour and fog."""
from __future__ import annotations

import bpy
from mathutils import Vector

# world rgb, key rgb/W, fill rgb/W, rim rgb/W, fog density, sun (outdoor key)
PRESETS = {
    "night_blue": ((0.05, 0.07, 0.16), (0.55, 0.65, 1.0), 1600, (0.3, 0.35, 0.6), 500, (0.4, 0.6, 1.0), 900, 0.015, False),
    "warm_interior": ((0.08, 0.06, 0.05), (1.0, 0.78, 0.55), 900, (1.0, 0.9, 0.8), 250, (1.0, 0.7, 0.4), 400, 0.004, False),
    "lab_white": ((0.35, 0.37, 0.40), (1.0, 1.0, 1.0), 1000, (0.95, 0.97, 1.0), 400, (1.0, 1.0, 1.0), 300, 0.0, False),
    "alarm_red": ((0.12, 0.01, 0.01), (1.0, 0.12, 0.06), 2000, (0.6, 0.1, 0.08), 500, (1.0, 0.3, 0.1), 900, 0.02, False),
    "golden_hour": ((0.5, 0.33, 0.18), (1.0, 0.62, 0.32), 4.5, (0.4, 0.5, 0.8), 150, (1.0, 0.8, 0.5), 300, 0.008, True),
    "horror_dark": ((0.03, 0.03, 0.05), (0.6, 0.7, 1.0), 1200, (0.25, 0.25, 0.35), 300, (0.5, 0.5, 0.7), 350, 0.02, False),
    "portal_glow": ((0.05, 0.02, 0.10), (0.6, 0.3, 1.0), 900, (0.2, 0.8, 1.0), 300, (1.0, 0.4, 1.0), 900, 0.015, False),
}


def _light(sc, name, kind, rgb, energy, loc, aim, size=3.0):
    data = bpy.data.lights.new(name, kind)
    data.color, data.energy = rgb, energy
    if kind == "AREA":
        data.size = size
    if kind == "SPOT":
        data.spot_size, data.spot_blend = 1.0, 0.4
    ob = bpy.data.objects.new(name, data)
    sc.collection.objects.link(ob)
    ob.location = loc
    tr = ob.constraints.new("TRACK_TO")
    tr.target = aim
    return ob


def apply_lighting(sc, preset: str, focus: Vector, fog_extra: float = 0.0):
    world_rgb, key_rgb, key_w, fill_rgb, fill_w, rim_rgb, rim_w, fog, sun = PRESETS[preset]
    aim = bpy.data.objects.new("light_aim", None)
    sc.collection.objects.link(aim)
    aim.location = focus + Vector((0, 0, 1.4))
    f = focus
    if sun:  # sun for outdoor sets; walls and ceilings block it indoors, so an area key always backs it up
        _light(sc, "sun", "SUN", key_rgb, key_w, f + Vector((8, -6, 5)), aim)
    _light(sc, "key", "AREA", key_rgb, 900 if sun else key_w, f + Vector((3.5, -4.5, 5.5)), aim, size=3.5)
    _light(sc, "fill", "AREA", fill_rgb, fill_w, f + Vector((-5, -3, 2.5)), aim, size=5)
    _light(sc, "rim", "SPOT", rim_rgb, rim_w, f + Vector((-2, 5, 4.5)), aim)
    w = bpy.data.worlds.new("world")
    sc.world = w
    bg = w.node_tree.nodes["Background"]
    bg.inputs["Color"].default_value = (*world_rgb, 1)
    bg.inputs["Strength"].default_value = 1.0
    density = fog + fog_extra
    if density > 0:
        vol = w.node_tree.nodes.new("ShaderNodeVolumePrincipled")
        vol.inputs["Density"].default_value = density
        vol.inputs["Color"].default_value = (*[min(1, c * 3 + 0.3) for c in world_rgb], 1)
        w.node_tree.links.new(vol.outputs[0], w.node_tree.nodes["World Output"].inputs["Volume"])
    ee = sc.eevee
    for attr, val in (("volumetric_tile_size", "8"), ("volumetric_samples", 32), ("use_shadows", True)):
        if hasattr(ee, attr):
            setattr(ee, attr, val)
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.look = "AgX - Medium High Contrast"
