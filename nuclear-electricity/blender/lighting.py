"""Lighting, World Atmosphere, and AgX Color Management for Blender 4.3."""
import math
import bpy
from materials import hex_to_rgba


def configure_color_management(scene, exposure=0.0):
    scene.view_settings.view_transform = "AgX"
    try:
        scene.view_settings.look = "AgX - Medium High Contrast"
    except Exception:
        scene.view_settings.look = "None"
    scene.view_settings.exposure = exposure
    scene.view_settings.gamma = 1.0


def set_world_mood(scene, mood: str):
    """Sets atmospheric world background without ever being flat pure black."""
    world = bpy.data.worlds.new(f"World_{mood}")
    scene.world = world
    world.use_nodes = True
    nt = world.node_tree
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputWorld")
    out.location = (500, 0)
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.location = (220, 100)
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])

    if mood == "studio_navy":
        bg.inputs["Color"].default_value = hex_to_rgba("#07111F")
        bg.inputs["Strength"].default_value = 0.75
    elif mood == "sunrise":
        # Malaysian coastal sunrise gradient
        tc = nt.nodes.new("ShaderNodeTexCoord")
        sep = nt.nodes.new("ShaderNodeSeparateXYZ")
        ramp = nt.nodes.new("ShaderNodeValToRGB")
        ramp.color_ramp.elements[0].position = 0.0
        ramp.color_ramp.elements[0].color = hex_to_rgba("#1C2C46")
        e_mid = ramp.color_ramp.elements.new(0.18)
        e_mid.color = hex_to_rgba("#E08B4F")
        ramp.color_ramp.elements[1].position = 0.55
        ramp.color_ramp.elements[1].color = hex_to_rgba("#2B5A8E")
        nt.links.new(tc.outputs["Generated"], sep.inputs["Vector"])
        nt.links.new(sep.outputs["Z"], ramp.inputs["Fac"])
        nt.links.new(ramp.outputs["Color"], bg.inputs["Color"])
        bg.inputs["Strength"].default_value = 1.35
    elif mood == "golden_hour":
        tc = nt.nodes.new("ShaderNodeTexCoord")
        sep = nt.nodes.new("ShaderNodeSeparateXYZ")
        ramp = nt.nodes.new("ShaderNodeValToRGB")
        ramp.color_ramp.elements[0].position = 0.0
        ramp.color_ramp.elements[0].color = hex_to_rgba("#243242")
        e_mid = ramp.color_ramp.elements.new(0.15)
        e_mid.color = hex_to_rgba("#F2A65A")
        ramp.color_ramp.elements[1].position = 0.50
        ramp.color_ramp.elements[1].color = hex_to_rgba("#386FA4")
        nt.links.new(tc.outputs["Generated"], sep.inputs["Vector"])
        nt.links.new(sep.outputs["Z"], ramp.inputs["Fac"])
        nt.links.new(ramp.outputs["Color"], bg.inputs["Color"])
        bg.inputs["Strength"].default_value = 1.45
    elif mood == "blue_hour":
        tc = nt.nodes.new("ShaderNodeTexCoord")
        sep = nt.nodes.new("ShaderNodeSeparateXYZ")
        ramp = nt.nodes.new("ShaderNodeValToRGB")
        ramp.color_ramp.elements[0].position = 0.0
        ramp.color_ramp.elements[0].color = hex_to_rgba("#091426")
        e_mid = ramp.color_ramp.elements.new(0.16)
        e_mid.color = hex_to_rgba("#1E3C66")
        ramp.color_ramp.elements[1].position = 0.55
        ramp.color_ramp.elements[1].color = hex_to_rgba("#0A1628")
        nt.links.new(tc.outputs["Generated"], sep.inputs["Vector"])
        nt.links.new(sep.outputs["Z"], ramp.inputs["Fac"])
        nt.links.new(ramp.outputs["Color"], bg.inputs["Color"])
        bg.inputs["Strength"].default_value = 0.95
    else:
        bg.inputs["Color"].default_value = hex_to_rgba("#0E1D33")
        bg.inputs["Strength"].default_value = 1.0


def add_sun(name, rotation_deg, energy=3.5, color_hex="#FFF1DC"):
    ldata = bpy.data.lights.new(name=name, type="SUN")
    ldata.energy = energy
    ldata.color = hex_to_rgba(color_hex)[:3]
    ldata.angle = math.radians(1.2)
    obj = bpy.data.objects.new(name=name, object_data=ldata)
    obj.rotation_euler = tuple(math.radians(a) for a in rotation_deg)
    bpy.context.collection.objects.link(obj)
    return obj


def add_area_light(name, location, rotation_deg, energy=400.0, size=6.0, color_hex="#FFFFFF"):
    ldata = bpy.data.lights.new(name=name, type="AREA")
    ldata.energy = energy
    ldata.size = size
    ldata.color = hex_to_rgba(color_hex)[:3]
    obj = bpy.data.objects.new(name=name, object_data=ldata)
    obj.location = location
    obj.rotation_euler = tuple(math.radians(a) for a in rotation_deg)
    bpy.context.collection.objects.link(obj)
    return obj


def add_point_light(name, location, energy=250.0, radius=0.4, color_hex="#00D9FF"):
    ldata = bpy.data.lights.new(name=name, type="POINT")
    ldata.energy = energy
    ldata.shadow_soft_size = radius
    ldata.color = hex_to_rgba(color_hex)[:3]
    obj = bpy.data.objects.new(name=name, object_data=ldata)
    obj.location = location
    bpy.context.collection.objects.link(obj)
    return obj


def setup_studio_three_point(center=(0, 0, 1.5), scale=1.0):
    cx, cy, cz = center
    add_area_light(
        "Key_Light",
        (cx - 8 * scale, cy - 8 * scale, cz + 7 * scale),
        (55, 0, -45),
        energy=1200 * scale * scale,
        size=5 * scale,
        color_hex="#FFF4E6",
    )
    add_area_light(
        "Fill_Light",
        (cx + 9 * scale, cy - 6 * scale, cz + 4 * scale),
        (68, 0, 50),
        energy=450 * scale * scale,
        size=7 * scale,
        color_hex="#9CC9FF",
    )
    add_area_light(
        "Rim_Light",
        (cx + 2 * scale, cy + 9 * scale, cz + 6 * scale),
        (115, 0, 180),
        energy=900 * scale * scale,
        size=4 * scale,
        color_hex="#00D9FF",
    )
