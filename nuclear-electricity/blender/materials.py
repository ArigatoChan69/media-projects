"""Procedural PBR Material Library for Blender 4.3 (World A Realistic + World B Stylized)."""
import bpy


def hex_to_rgba(hex_str: str, alpha: float = 1.0):
    h = hex_str.lstrip("#")
    r = int(h[0:2], 16) / 255.0
    g = int(h[2:4], 16) / 255.0
    b = int(h[4:6], 16) / 255.0
    # Convert sRGB to linear for Blender shader inputs
    def lin(c):
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    return (lin(r), lin(g), lin(b), alpha)


def _new_mat(name: str):
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    out.location = (600, 0)
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.location = (250, 0)
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def _add_noise_bump(mat, scale=12.0, detail=6.0, strength=0.15, rough_var=0.0):
    nt = mat.node_tree
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    tex_coord = nt.nodes.new("ShaderNodeTexCoord")
    tex_coord.location = (-600, -100)
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.location = (-350, -100)
    noise.inputs["Scale"].default_value = scale
    noise.inputs["Detail"].default_value = detail
    nt.links.new(tex_coord.outputs["Object"], noise.inputs["Vector"])

    bump = nt.nodes.new("ShaderNodeBump")
    bump.location = (0, -200)
    bump.inputs["Strength"].default_value = strength
    bump.inputs["Distance"].default_value = 0.04
    nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])

    if rough_var > 0.0:
        mr = nt.nodes.new("ShaderNodeMapRange")
        mr.location = (-80, 40)
        base_r = bsdf.inputs["Roughness"].default_value
        mr.inputs["To Min"].default_value = max(0.05, base_r - rough_var)
        mr.inputs["To Max"].default_value = min(0.98, base_r + rough_var)
        nt.links.new(noise.outputs["Fac"], mr.inputs["Value"])
        nt.links.new(mr.outputs["Result"], bsdf.inputs["Roughness"])


def build_material_library():
    mats = {}

    # --- WORLD A: REALISTIC ENGINEERING ---
    m = _new_mat("Concrete_Weathered")
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = hex_to_rgba("#8A8F94")
    b.inputs["Roughness"].default_value = 0.84
    _add_noise_bump(m, scale=6.0, detail=8.0, strength=0.22, rough_var=0.1)
    mats["concrete"] = m

    m = _new_mat("Steel_Brushed")
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = hex_to_rgba("#697783")
    b.inputs["Metallic"].default_value = 0.88
    b.inputs["Roughness"].default_value = 0.34
    _add_noise_bump(m, scale=28.0, detail=6.0, strength=0.06, rough_var=0.08)
    mats["steel"] = m

    m = _new_mat("Steel_Dark_Industrial")
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = hex_to_rgba("#2B3540")
    b.inputs["Metallic"].default_value = 0.82
    b.inputs["Roughness"].default_value = 0.42
    _add_noise_bump(m, scale=18.0, detail=5.0, strength=0.08, rough_var=0.08)
    mats["steel_dark"] = m

    m = _new_mat("Steel_Chrome_Shaft")
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = hex_to_rgba("#C8D2DC")
    b.inputs["Metallic"].default_value = 0.96
    b.inputs["Roughness"].default_value = 0.16
    mats["chrome"] = m

    m = _new_mat("Copper_Winding")
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = hex_to_rgba("#C86D3B")
    b.inputs["Metallic"].default_value = 0.94
    b.inputs["Roughness"].default_value = 0.24
    _add_noise_bump(m, scale=40.0, detail=4.0, strength=0.05)
    mats["copper"] = m

    m = _new_mat("Porcelain_Insulator")
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = hex_to_rgba("#7C4730")
    b.inputs["Roughness"].default_value = 0.14
    if "Coat Weight" in b.inputs:
        b.inputs["Coat Weight"].default_value = 0.8
    mats["porcelain"] = m

    m = _new_mat("Transformer_Tank_Grey")
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = hex_to_rgba("#4E5B66")
    b.inputs["Metallic"].default_value = 0.45
    b.inputs["Roughness"].default_value = 0.48
    _add_noise_bump(m, scale=10.0, detail=4.0, strength=0.07)
    mats["tank_grey"] = m

    m = _new_mat("Glass_Cutaway")
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = hex_to_rgba("#B8E2F2", 0.25)
    b.inputs["Roughness"].default_value = 0.08
    b.inputs["Alpha"].default_value = 0.24
    mats["glass"] = m

    m = _new_mat("Tropical_Terrain")
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = hex_to_rgba("#2B5E3A")
    b.inputs["Roughness"].default_value = 0.88
    _add_noise_bump(m, scale=0.15, detail=8.0, strength=0.35, rough_var=0.08)
    mats["terrain"] = m

    m = _new_mat("Tropical_Foliage")
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = hex_to_rgba("#1E4D2B")
    b.inputs["Roughness"].default_value = 0.72
    mats["foliage"] = m

    m = _new_mat("River_Water")
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = hex_to_rgba("#143B5C")
    b.inputs["Roughness"].default_value = 0.08
    _add_noise_bump(m, scale=2.5, detail=6.0, strength=0.05)
    mats["water"] = m

    m = _new_mat("Asphalt_Road")
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = hex_to_rgba("#24282E")
    b.inputs["Roughness"].default_value = 0.82
    _add_noise_bump(m, scale=20.0, detail=6.0, strength=0.12)
    mats["asphalt"] = m

    m = _new_mat("Gravel_Substation")
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = hex_to_rgba("#6E7173")
    b.inputs["Roughness"].default_value = 0.94
    _add_noise_bump(m, scale=45.0, detail=10.0, strength=0.35)
    mats["gravel"] = m

    m = _new_mat("Malaysian_Wall_Cream")
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = hex_to_rgba("#DDD7C8")
    b.inputs["Roughness"].default_value = 0.75
    _add_noise_bump(m, scale=12.0, detail=4.0, strength=0.05)
    mats["wall_cream"] = m

    m = _new_mat("Malaysian_Roof_Terracotta")
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = hex_to_rgba("#8F3D29")
    b.inputs["Roughness"].default_value = 0.65
    _add_noise_bump(m, scale=18.0, detail=5.0, strength=0.14)
    mats["roof_tile"] = m

    m = _new_mat("Phone_Body_Matte")
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = hex_to_rgba("#161B24")
    b.inputs["Metallic"].default_value = 0.7
    b.inputs["Roughness"].default_value = 0.22
    mats["phone_body"] = m

    m = _new_mat("Cable_Jacket")
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = hex_to_rgba("#1C222B")
    b.inputs["Roughness"].default_value = 0.55
    mats["cable_dark"] = m

    # --- WORLD B: STYLIZED ENERGY VISUALIZATION ---
    def make_emissive(name, hex_col, strength=6.0, alpha=1.0):
        mat = _new_mat(name)
        bsdf = mat.node_tree.nodes["Principled BSDF"]
        col = hex_to_rgba(hex_col, alpha)
        bsdf.inputs["Base Color"].default_value = col
        bsdf.inputs["Emission Color"].default_value = col
        bsdf.inputs["Emission Strength"].default_value = strength
        bsdf.inputs["Roughness"].default_value = 0.2
        if alpha < 1.0:
            bsdf.inputs["Alpha"].default_value = alpha
        return mat

    mats["energy_cyan"] = make_emissive("Energy_Electric_Cyan", "#00D9FF", strength=7.5)
    mats["energy_amber"] = make_emissive("Energy_Thermal_Amber", "#FF941F", strength=7.0)
    mats["energy_gold"] = make_emissive("Energy_Mechanical_Gold", "#E8BC65", strength=6.0)
    mats["energy_red"] = make_emissive("Energy_Signal_Red", "#FF354D", strength=8.0)
    mats["cold_water"] = make_emissive("Fluid_Cold_Water", "#287DFF", strength=2.4)
    mats["cooling_turquoise"] = make_emissive("Fluid_Cooling_Turquoise", "#17B8B0", strength=2.2)
    mats["steam_silver"] = make_emissive("Fluid_Steam_Silver", "#E6EDF4", strength=1.8, alpha=0.55)
    mats["warm_light"] = make_emissive("Light_Warm_EndUse", "#FFE4B5", strength=9.0)
    mats["uranium_proton"] = make_emissive("Uranium_Proton_Amber", "#FF8C1A", strength=4.5)
    mats["uranium_neutron"] = make_emissive("Uranium_Neutron_Blue", "#3B9EFF", strength=3.8)
    mats["phase_a"] = make_emissive("Phase_A_Red", "#FF4258", strength=5.5)
    mats["phase_b"] = make_emissive("Phase_B_Gold", "#F5C542", strength=5.5)
    mats["phase_c"] = make_emissive("Phase_C_Cyan", "#00D9FF", strength=5.5)
    mats["city_window"] = make_emissive("City_Window_Glow", "#FFD99B", strength=5.0)

    return mats
