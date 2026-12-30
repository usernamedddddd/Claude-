"""Low poly 3D style (inside bpy): faceted flat colours, one sun with hard shadows, drawn by the Workbench engine.

Workbench has no lamps, so each lighting preset is a colour the whole scene is tinted with; glows stay untinted."""
from __future__ import annotations

import bpy

from .toon import BIG

EXPOSURE = 1.15  # Workbench's studio light leaves flat colours about a stop dark

# tint, sky, sun direction (towards the light), shadow strength
MOOD = {
    "golden_hour": ((1.0, 0.93, 0.84), (0.98, 0.72, 0.50), (-0.55, -0.45, 0.70), 0.42),
    "warm_interior": ((1.0, 0.92, 0.80), (0.30, 0.22, 0.17), (-0.35, -0.55, 0.76), 0.35),
    "lab_white": ((0.96, 0.99, 1.04), (0.80, 0.88, 0.94), (-0.30, -0.50, 0.81), 0.30),
    "night_blue": ((0.46, 0.56, 0.92), (0.07, 0.10, 0.24), (0.50, -0.45, 0.74), 0.50),
    "horror_dark": ((0.34, 0.38, 0.52), (0.03, 0.04, 0.07), (0.55, -0.30, 0.78), 0.60),
    "alarm_red": ((1.0, 0.42, 0.36), (0.20, 0.03, 0.04), (-0.40, -0.50, 0.77), 0.50),
    "portal_glow": ((0.72, 0.58, 1.05), (0.16, 0.08, 0.32), (0.35, -0.55, 0.76), 0.45),
}


def _colour(m) -> tuple[tuple, bool]:
    """A material's main colour and whether it glows, read from its node tree."""
    bsdf = m.node_tree.nodes.get("Principled BSDF") if m.node_tree else None
    if bsdf is None:
        em = next((n for n in (m.node_tree.nodes if m.node_tree else ()) if n.type == "EMISSION"), None)
        return (tuple(em.inputs["Color"].default_value[:3]), True) if em else (tuple(m.diffuse_color[:3]), False)
    if bsdf.inputs["Emission Strength"].default_value > 0:
        return tuple(bsdf.inputs["Emission Color"].default_value[:3]), True
    base = bsdf.inputs["Base Color"]
    if base.is_linked:
        n = base.links[0].from_node
        if n.type == "VALTORGB":
            return tuple(n.color_ramp.elements[-1].color[:3]), False
        if "Color1" in n.inputs:
            return tuple(n.inputs["Color1"].default_value[:3]), False
    return tuple(base.default_value[:3]), False


def restyle(sc, lighting: str) -> None:
    tint, sky, sun, dark = MOOD[lighting]
    for m in bpy.data.materials:
        rgb, glow = _colour(m)
        m.diffuse_color = (*(rgb if glow else [min(1.0, c * t) for c, t in zip(rgb, tint)]), 1)
        m.roughness, m.metallic = 1.0, 0.0
    for me in bpy.data.meshes:
        me.polygons.foreach_set("use_smooth", [False] * len(me.polygons))
    for ob in sc.objects:  # walls, ceilings and ground would shade whole rooms: only people and props cast shadows
        ob.display.show_shadows = ob.type == "MESH" and max(ob.dimensions) <= BIG
    sc.render.engine = "BLENDER_WORKBENCH"
    sh = sc.display.shading
    sh.light, sh.color_type = "STUDIO", "MATERIAL"
    sh.show_shadows, sh.shadow_intensity = True, dark
    sh.show_cavity, sh.show_object_outline, sh.show_specular_highlight = False, False, False
    sc.display.light_direction = (sun[0], sun[2], -sun[1])  # Workbench's axes: y is up, z faces the viewer
    sc.display.shadow_shift, sc.display.shadow_focus = 0.05, 0.6
    sc.display.render_aa = "FXAA"  # a third of the time of 8 samples, so shots can be drawn at full size
    sh.background_type = "WORLD"
    if sc.world:
        sc.world.color = [c ** 1.2 / 2 ** EXPOSURE for c in sky]  # the sky is given as it should appear
    sc.view_settings.view_transform, sc.view_settings.look = "Standard", "None"
    sc.view_settings.exposure, sc.view_settings.gamma = EXPOSURE, 1.2
