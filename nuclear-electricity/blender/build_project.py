"""Master Blender 4.3 scene builder: generates all 14 editable .blend files from Rust's production_bundle.json."""
import argparse
import json
import math
import os
import random
import sys
import bpy

# Allow importing sibling modules in blender/
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

from materials import build_material_library
from lighting import (
    configure_color_management,
    set_world_mood,
    add_sun,
    add_area_light,
    add_point_light,
    setup_studio_three_point,
)
from camera_rig import build_camera_rig
from procedural_assets import (
    assign_mat,
    make_box,
    make_cyl,
    make_curve_tube,
    add_energy_thread,
    build_smartphone_and_charger,
    build_cooling_tower,
    build_containment_dome,
    build_lattice_tower,
    build_tropical_terrain,
    build_power_transformer,
    build_turbine_assembly,
    build_synchronous_generator,
)


def reset_scene(scene_spec: dict):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_EEVEE_NEXT"
    scene.render.resolution_x = 1920
    scene.render.resolution_y = 1080
    scene.render.fps = 60
    scene.frame_start = int(scene_spec["start_frame"])
    scene.frame_end = int(scene_spec["end_frame"])
    scene.frame_set(int(scene_spec["start_frame"]))
    configure_color_management(scene, exposure=0.1)
    return scene


def build_scene_01(scene, spec, bundle, mats):
    set_world_mood(scene, "studio_navy")
    setup_studio_three_point((0, 0, 0.5), scale=0.6)
    make_box("Desk_Surface", (12.0, 28.0, 0.2), (0, 6.0, -0.1), mat=mats["steel_dark"], bevel=0.0)
    build_smartphone_and_charger(mats, (0, 0, 0), spec["start_frame"], spec["end_frame"])
    # Stylized reverse match-cut portal rings leading into the atomic nucleus
    for i in range(10):
        bpy.ops.mesh.primitive_torus_add(
            major_radius=1.2 + i * 0.15,
            minor_radius=0.03,
            location=(0, 3.0 + i * 1.9, 0.5),
            rotation=(math.pi / 2.0, 0, 0),
        )
        assign_mat(bpy.context.active_object, mats["energy_cyan"] if i < 7 else mats["energy_amber"])
    # Distant glowing atomic nucleus at end of reverse dive
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.55, location=(0, 22.0, 0.5))
    assign_mat(bpy.context.active_object, mats["energy_amber"])
    add_point_light("Atom_Core_Glow", (0, 21.0, 0.8), energy=800, color_hex="#FF941F")


def build_scene_02(scene, spec, bundle, mats):
    set_world_mood(scene, "sunrise")
    add_sun("Sunrise_Sun", (68, 12, -38), energy=4.5, color_hex="#FFD29D")
    add_area_light("Sky_Fill", (-20, -40, 45), (35, 0, -20), energy=12000, size=30, color_hex="#88B8F0")
    # Coastal terrain & water
    make_box("Coastal_Ground", (240, 220, 1.0), (0, 15, -0.5), mat=mats["terrain"], bevel=0.0)
    make_box("Coastal_Water", (260, 120, 0.4), (0, -90, -0.8), mat=mats["water"], bevel=0.0)
    make_box("Station_Pad", (95, 70, 0.4), (0, 0, 0.2), mat=mats["concrete"], bevel=0.05)
    # Reactor Containment Dome
    build_containment_dome((-14, 0, 0.4), radius=10.5, cyl_h=16.0, mats=mats)
    # Turbine Hall
    make_box("Turbine_Hall", (28, 16, 12.5), (14, -2, 6.6), mat=mats["steel"], bevel=0.15)
    make_box("Turbine_Hall_Roof", (29, 17, 1.0), (14, -2, 13.2), mat=mats["steel_dark"], bevel=0.1)
    # Two Hyperbolic Cooling Towers
    build_cooling_tower("CoolingTower_A", (-34, 24, 0.4), 34.0, 11.5, 6.2, 7.2, mats)
    build_cooling_tower("CoolingTower_B", (-8, 28, 0.4), 34.0, 11.5, 6.2, 7.2, mats)
    # Switchyard & starter transmission tower
    build_power_transformer("Station_GSU", (34, -2, 0.4), mats, scale=0.85)
    build_lattice_tower("Station_OutTower", (48, 8, 0.4), mats, height=24.0)
    add_energy_thread(
        "Station_EnergyThread",
        [(-14, 0, 9.0), (14, -2, 8.0), (34, -2, 5.5), (48, 8, 18.0)],
        mats["energy_amber"],
        spec["start_frame"],
        spec["end_frame"],
        radius=0.22,
    )


def build_scene_03(scene, spec, bundle, mats):
    set_world_mood(scene, "studio_navy")
    setup_studio_three_point((0, 0, 0), scale=1.0)
    add_point_light("Fission_Flash", (0, 0, 0), energy=1800, color_hex="#FF941F")
    sf, ef = spec["start_frame"], spec["end_frame"]
    f_split = sf + 520

    # Two daughter cluster pivots (Ba-141 & Kr-92) starting together as U-235
    rng = random.Random(235)
    piv_a = bpy.data.objects.new("Daughter_A", None)
    piv_b = bpy.data.objects.new("Daughter_B", None)
    bpy.context.collection.objects.link(piv_a)
    bpy.context.collection.objects.link(piv_b)

    for i in range(64):
        phi = rng.uniform(0, math.pi)
        th = rng.uniform(0, 2 * math.pi)
        r = rng.uniform(0.15, 1.05)
        pos = (r * math.sin(phi) * math.cos(th), r * math.sin(phi) * math.sin(th), r * math.cos(phi))
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.26, segments=16, ring_count=12, location=pos)
        nuc = bpy.context.active_object
        nuc.name = f"Nucleon_{i}"
        bpy.ops.object.shade_smooth()
        assign_mat(nuc, mats["uranium_proton"] if i % 2 == 0 else mats["uranium_neutron"])
        nuc.parent = piv_a if pos[0] < 0 else piv_b

    # Animate fission split
    for piv, dx in [(piv_a, -2.8), (piv_b, 2.8)]:
        piv.location = (0, 0, 0)
        piv.keyframe_insert(data_path="location", frame=sf)
        piv.keyframe_insert(data_path="location", frame=f_split)
        piv.location = (dx, 0.35 if dx > 0 else -0.35, 0.2 if dx > 0 else -0.2)
        piv.keyframe_insert(data_path="location", frame=ef)

    # Incoming thermal neutron
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.25, location=(-6.5, 0, 0))
    n_in = bpy.context.active_object
    n_in.name = "Incoming_Neutron"
    bpy.ops.object.shade_smooth()
    assign_mat(n_in, mats["energy_cyan"])
    n_in.keyframe_insert(data_path="location", frame=sf)
    n_in.location = (0, 0, 0)
    n_in.keyframe_insert(data_path="location", frame=f_split)

    # 3 Released neutrons for chain reaction
    for k, vec in enumerate([(4.5, 2.6, 1.4), (5.2, -2.1, 0.8), (3.6, 0.5, -2.8)]):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.22, location=(0, 0, 0))
        rn = bpy.context.active_object
        rn.name = f"Released_Neutron_{k}"
        bpy.ops.object.shade_smooth()
        assign_mat(rn, mats["energy_cyan"])
        rn.keyframe_insert(data_path="location", frame=f_split)
        rn.location = vec
        rn.keyframe_insert(data_path="location", frame=ef)

    # Ambient orbital rings
    for r_ang in [(30, 15, 0), (-40, 25, 45), (70, -20, 90)]:
        bpy.ops.mesh.primitive_torus_add(
            major_radius=3.8,
            minor_radius=0.025,
            rotation=tuple(math.radians(a) for a in r_ang),
        )
        assign_mat(bpy.context.active_object, mats["energy_amber"])


def build_scene_04(scene, spec, bundle, mats):
    set_world_mood(scene, "studio_navy")
    setup_studio_three_point((0, 0, 4.5), scale=1.5)
    sf, ef = spec["start_frame"], spec["end_frame"]
    make_box("PWR_Floor", (28, 16, 0.4), (0, 0, -0.2), mat=mats["concrete"], bevel=0.05)

    # Reactor Pressure Vessel (left, x=-6) with clean steel rings & visible fuel rod bundle
    for rz in (0.6, 3.8, 7.0):
        bpy.ops.mesh.primitive_torus_add(major_radius=2.15, minor_radius=0.12, location=(-6.0, 0, rz))
        assign_mat(bpy.context.active_object, mats["steel"])
    for fx in (-0.8, -0.25, 0.25, 0.8):
        for fy in (-0.6, 0.0, 0.6):
            make_cyl(f"FuelRod_{fx}_{fy}", 0.12, 3.8, (-6.0 + fx, fy, 3.0), verts=12, mat=mats["energy_amber"])

    # Steam Generator (center-right, x=2.5) with clean cutaway rings & U-tubes
    for rz in (0.6, 4.5, 8.4):
        bpy.ops.mesh.primitive_torus_add(major_radius=1.9, minor_radius=0.11, location=(2.5, 0, rz))
        assign_mat(bpy.context.active_object, mats["steel"])
    # Separated primary hot leg (amber) -> U-tube -> cold leg (red-orange)
    prim_pts = [(-4.0, 0, 5.4), (-1.0, 0, 5.4), (1.8, 0, 5.4), (2.5, 0, 7.2), (3.2, 0, 5.4), (3.2, 0, 2.2), (-1.0, 0, 2.2), (-4.0, 0, 2.2)]
    add_energy_thread("Primary_Coolant_Loop", prim_pts, mats["energy_amber"], sf, ef, radius=0.22)

    # Secondary water (blue) boiling to steam (silver white) exiting top
    sec_in = [(8.5, 0, 1.5), (5.5, 0, 1.5), (3.9, 0, 2.5)]
    make_curve_tube("Secondary_Feedwater", sec_in, bevel_depth=0.22, mat=mats["cold_water"])
    sec_steam = [(2.5, 0, 8.6), (2.5, 0, 9.8), (6.5, 0, 9.8), (10.5, 0, 8.0)]
    add_energy_thread("Secondary_Steam_Line", sec_steam, mats["steam_silver"], sf, ef, radius=0.26)

    # Cooling water turquoise pipe at bottom right
    make_curve_tube("Cooling_Water_Loop", [(8.5, -2.5, 0.8), (11.5, -2.5, 0.8), (11.5, 2.5, 0.8), (8.5, 2.5, 0.8)], bevel_depth=0.18, mat=mats["cooling_turquoise"])


def build_scene_05(scene, spec, bundle, mats):
    set_world_mood(scene, "studio_navy")
    setup_studio_three_point((0, 0, 1.5), scale=1.3)
    make_box("Turbine_Floor", (24, 16, 0.4), (0, 0, -4.4), mat=mats["concrete"], bevel=0.0)
    build_turbine_assembly(bundle["turbine_stages"], mats, spec["start_frame"], spec["end_frame"])


def build_scene_06(scene, spec, bundle, mats):
    set_world_mood(scene, "studio_navy")
    setup_studio_three_point((0, 0, 1.5), scale=1.1)
    make_box("Gen_Base", (18, 12, 0.4), (0, 0, -0.8), mat=mats["steel_dark"], bevel=0.05)
    build_synchronous_generator(bundle["generator_field_lines"], mats, spec["start_frame"], spec["end_frame"])


def build_scene_07(scene, spec, bundle, mats):
    set_world_mood(scene, "studio_navy")
    setup_studio_three_point((0, 0, 3.0), scale=1.4)
    make_box("Transformer_Pad", (18, 14, 0.5), (0, 0, -0.25), mat=mats["concrete"], bevel=0.06)
    build_power_transformer("GSU_20kV_to_275kV", (0, 0, 0), mats, scale=1.25, cutaway=True)
    # Generator 20 kV incoming busbars (left) -> 275 kV outgoing conductors (top-right)
    add_energy_thread(
        "StepUp_EnergyThread",
        [(-8.0, 0, 2.4), (-3.0, 0, 2.4), (0.0, -0.1, 3.0), (1.75, -0.6, 7.8), (8.5, -0.6, 9.2)],
        mats["energy_cyan"],
        spec["start_frame"],
        spec["end_frame"],
        radius=0.09,
    )


def build_scene_08(scene, spec, bundle, mats):
    set_world_mood(scene, "golden_hour")
    add_sun("GoldenHour_Sun", (72, 18, -42), energy=5.0, color_hex="#FFC987")
    add_area_light("Tropical_Sky", (0, -60, 80), (30, 0, 0), energy=15000, size=60, color_hex="#7FB4E8")
    build_tropical_terrain(mats, size=460.0, seed=275)

    tx_data = bundle["transmission"]
    for idx, pos in enumerate(tx_data["tower_positions"]):
        build_lattice_tower(f"Pylon_{idx:02d}", pos, mats, height=26.5)

    for idx, span in enumerate(tx_data["conductor_spans"]):
        make_curve_tube(f"Conductor_{idx:02d}", span["points"], bevel_depth=0.075, mat=mats["chrome"], resolution=3)

    for idx, span in enumerate(tx_data["earth_wire_spans"]):
        make_curve_tube(f"EarthWire_{idx:02d}", span["points"], bevel_depth=0.04, mat=mats["steel"], resolution=2)

    # Cyan Energy Thread travelling along one representative 275 kV conductor
    all_pts = []
    for idx in range(0, len(tx_data["conductor_spans"]), 6):
        all_pts.extend(tx_data["conductor_spans"][idx]["points"])
    if all_pts:
        add_energy_thread("HV_Grid_EnergyThread", all_pts, mats["energy_cyan"], spec["start_frame"], spec["end_frame"], radius=0.12)


def build_scene_09(scene, spec, bundle, mats):
    set_world_mood(scene, "golden_hour")
    add_sun("Substation_Sun", (62, 20, -35), energy=4.0, color_hex="#FFE2BA")
    make_box("Substation_Gravel", (70, 55, 0.4), (0, 0, -0.2), mat=mats["gravel"], bevel=0.0)
    # 3 Power Transformers (275->132->33 kV)
    for i, x in enumerate((-14, 0, 14)):
        build_power_transformer(f"Sub_Tx_{i}", (x, 4, 0), mats, scale=0.85)
    # Switchyard steel gantries & overhead busbars
    for gx in (-18, -6, 6, 18):
        make_box(f"Gantry_ColL_{gx}", (0.5, 0.5, 11.0), (gx, -10, 5.5), mat=mats["steel"], bevel=0.03)
        make_box(f"Gantry_ColR_{gx}", (0.5, 0.5, 11.0), (gx, 14, 5.5), mat=mats["steel"], bevel=0.03)
        make_box(f"Gantry_Beam_{gx}", (0.5, 24.5, 0.6), (gx, 2, 10.8), mat=mats["steel"], bevel=0.03)
    # Circuit breakers & control building
    for bx in (-12, -4, 4, 12):
        make_cyl(f"SF6_Breaker_{bx}", 0.25, 3.2, (bx, -6, 1.6), mat=mats["porcelain"])
    make_box("Control_Building", (12, 8, 4.5), (-22, -12, 2.25), mat=mats["wall_cream"], bevel=0.08)
    # Spatially aligned glowing single-line diagram hovering above switchyard
    add_energy_thread(
        "SingleLine_Route",
        [(-18, -8, 10.5), (-14, 4, 6.2), (0, 4, 6.2), (14, 4, 6.2), (22, -6, 6.2)],
        mats["energy_cyan"],
        spec["start_frame"],
        spec["end_frame"],
        radius=0.14,
    )


def build_scene_10(scene, spec, bundle, mats):
    set_world_mood(scene, "blue_hour")
    add_sun("Evening_Sun", (76, 10, -50), energy=2.2, color_hex="#FFB07C")
    make_box("Suburb_Ground", (90, 70, 0.4), (0, 0, -0.2), mat=mats["terrain"], bevel=0.0)
    make_box("Suburb_Road", (90, 8.5, 0.08), (0, -6, 0.04), mat=mats["asphalt"], bevel=0.0)
    # Local 11 kV -> 400/230 V compact distribution substation
    make_box("Local_PE_House", (6.5, 5.0, 3.8), (0, 2, 1.9), mat=mats["wall_cream"], bevel=0.06)
    make_box("Local_PE_Roof", (7.0, 5.5, 0.5), (0, 2, 4.0), mat=mats["roof_tile"], bevel=0.05)
    # Overhead 33/11 kV concrete poles
    for px in (-24, -12, 12, 24):
        make_cyl(f"Pole_{px}", 0.18, 9.5, (px, -1.5, 4.75), mat=mats["concrete"])
        make_box(f"CrossArm_{px}", (0.2, 2.6, 0.2), (px, -1.5, 8.8), mat=mats["steel"], bevel=0.02)
    # Underground 3-phase + neutral cutaway trench splitting to Factory, Shop, House
    for idx, (col_mat, dy) in enumerate([(mats["phase_a"], -0.4), (mats["phase_b"], 0.0), (mats["phase_c"], 0.4), (mats["steam_silver"], 0.8)]):
        make_curve_tube(f"Dist_Cable_{idx}", [(-18, -3 + dy, 0.25), (0, -3 + dy, 0.25), (16, -3 + dy, 0.25)], bevel_depth=0.08, mat=col_mat)
    # 3 destination silhouettes
    make_box("Dest_Factory", (10, 8, 6), (18, 12, 3.0), mat=mats["steel"], bevel=0.1)
    make_box("Dest_Shop", (8, 6, 4.5), (18, -14, 2.25), mat=mats["wall_cream"], bevel=0.08)
    make_box("Dest_House", (7, 6, 3.8), (-16, 12, 1.9), mat=mats["wall_cream"], bevel=0.08)


def build_scene_11(scene, spec, bundle, mats):
    set_world_mood(scene, "studio_navy")
    setup_studio_three_point((0, 0, 3.0), scale=1.6)
    sf, ef = spec["start_frame"], spec["end_frame"]
    make_box("Factory_Floor", (34, 22, 0.4), (0, 0, -0.2), mat=mats["concrete"], bevel=0.0)
    # Customer 11kV switchgear & 400V transformer
    make_box("MV_Switchgear", (4.2, 1.8, 2.8), (-10, 5, 1.4), mat=mats["steel_dark"], bevel=0.05)
    build_power_transformer("Factory_400V_Tx", (-4, 6, 0), mats, scale=0.55)
    # Automated conveyor belt
    make_box("Conveyor_Frame", (16.0, 2.0, 0.8), (1.0, -1.5, 0.8), mat=mats["steel"], bevel=0.04)
    for k in range(5):
        box = make_box(f"Product_{k}", (0.85, 0.85, 0.65), (-5.5 + k * 2.8, -1.5, 1.55), mat=mats["energy_gold"], bevel=0.04)
        box.keyframe_insert(data_path="location", frame=sf)
        box.location = (box.location.x + 6.0, -1.5, 1.55)
        box.keyframe_insert(data_path="location", frame=ef)
    # Cutaway 400V 3-phase induction motor with spinning shaft
    make_cyl("InductionMotor_Body", 1.15, 2.2, (5.0, 2.5, 1.3), rotation=(0, math.pi / 2.0, 0), verts=32, mat=mats["steel_dark"])
    m_shaft = make_cyl("InductionMotor_Shaft", 0.25, 3.6, (5.0, 2.5, 1.3), rotation=(0, math.pi / 2.0, 0), verts=24, mat=mats["chrome"])
    m_shaft.rotation_euler = (0, math.pi / 2.0, 0)
    m_shaft.keyframe_insert(data_path="rotation_euler", frame=sf)
    m_shaft.rotation_euler = (math.radians(3600), math.pi / 2.0, 0)
    m_shaft.keyframe_insert(data_path="rotation_euler", frame=ef)
    add_energy_thread("Factory_EnergyThread", [(-10, 5, 2.2), (-4, 6, 2.5), (5.0, 2.5, 2.0), (1.0, -1.5, 1.4)], mats["energy_cyan"], sf, ef, radius=0.08)


def build_scene_12(scene, spec, bundle, mats):
    set_world_mood(scene, "blue_hour")
    add_area_light("Shop_Warm_Key", (0, 0, 3.8), (0, 0, 0), energy=1600, size=5.0, color_hex="#FFE2B3")
    add_area_light("Street_Blue_Fill", (-8, -10, 5), (55, 0, -35), energy=800, size=6.0, color_hex="#4A8FE7")
    make_box("Shop_Floor", (20, 16, 0.3), (0, 0, -0.15), mat=mats["concrete"], bevel=0.0)
    # Malaysian shoplot walls & illuminated signage
    make_box("Shop_BackWall", (14, 0.4, 4.4), (0, 4.5, 2.2), mat=mats["wall_cream"], bevel=0.04)
    make_box("Shop_Signboard", (10.5, 0.35, 1.25), (0, -3.5, 4.4), mat=mats["energy_amber"], bevel=0.05)
    # Cafe counter + espresso machine
    make_box("Cafe_Counter", (5.0, 1.2, 1.05), (-2.2, 1.5, 0.52), mat=mats["steel_dark"], bevel=0.04)
    make_box("Espresso_Machine", (1.2, 0.7, 0.85), (-2.2, 1.5, 1.48), mat=mats["chrome"], bevel=0.04)
    # Glass-door beverage refrigerator
    make_box("Shop_Fridge", (1.6, 1.0, 2.4), (3.4, 3.2, 1.2), mat=mats["steel"], bevel=0.05)
    make_box("Shop_Fridge_Glow", (1.3, 0.1, 2.0), (3.4, 2.65, 1.2), mat=mats["energy_cyan"], bevel=0.02)
    # Warm pendant lights
    for lx in (-3.0, 0.0, 3.0):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.25, location=(lx, 0.5, 3.4))
        assign_mat(bpy.context.active_object, mats["warm_light"])
    add_energy_thread("Shop_EnergyThread", [(-6, 4, 2.5), (-2.2, 1.5, 1.6), (3.4, 3.2, 1.8), (0, 0.5, 3.4)], mats["energy_cyan"], spec["start_frame"], spec["end_frame"], radius=0.06)


def build_scene_13(scene, spec, bundle, mats):
    set_world_mood(scene, "blue_hour")
    add_area_light("BlueHour_Sky", (-10, -14, 12), (48, 0, -30), energy=1200, size=10, color_hex="#3A72B8")
    add_point_light("Porch_Warm", (-2.5, -4.5, 2.8), energy=350, color_hex="#FFD59E")
    add_point_light("Room_Warm", (2.8, 0.0, 2.6), energy=400, color_hex="#FFE4B5")
    make_box("House_Lot", (24, 20, 0.3), (0, 0, -0.15), mat=mats["asphalt"], bevel=0.0)
    # Malaysian terrace house cutaway shell
    make_box("House_BackWall", (11.0, 0.35, 4.6), (0, 3.2, 2.3), mat=mats["wall_cream"], bevel=0.05)
    make_box("House_LeftWall", (0.35, 6.8, 4.6), (-5.4, 0, 2.3), mat=mats["wall_cream"], bevel=0.05)
    make_box("House_Roof", (12.2, 8.2, 0.5), (0, 0.2, 5.0), rotation=(math.radians(14), 0, 0), mat=mats["roof_tile"], bevel=0.05)
    # Electricity Meter -> Residential DB -> Wall Socket -> Charger -> Smartphone
    make_box("TNB_Meter", (0.55, 0.25, 0.7), (-4.6, -2.5, 1.8), mat=mats["steel"], bevel=0.03)
    make_box("Distribution_Board", (0.95, 0.25, 0.65), (-2.4, 2.9, 2.2), mat=mats["steel_dark"], bevel=0.03)
    make_box("Bedroom_Table", (1.8, 1.0, 0.85), (3.8, 0.2, 0.42), mat=mats["steel_dark"], bevel=0.03)
    build_smartphone_and_charger(mats, (3.8, 0.2, 0.88), spec["start_frame"], spec["end_frame"])
    add_energy_thread(
        "Residential_EnergyThread",
        [(-5.4, -2.5, 1.8), (-4.6, -2.5, 1.8), (-2.4, 2.8, 2.2), (3.8, 2.8, 1.2), (3.8, 0.2, 0.95)],
        mats["energy_cyan"],
        spec["start_frame"],
        spec["end_frame"],
        radius=0.05,
    )


def build_scene_14(scene, spec, bundle, mats):
    set_world_mood(scene, "blue_hour")
    add_area_light("Night_Moon", (-40, -60, 75), (40, 0, -25), energy=9000, size=35, color_hex="#3E6FA8")
    make_box("City_Ground", (320, 320, 0.4), (0, 30, -0.2), mat=mats["asphalt"], bevel=0.0)
    # Foreground bedroom table & charging smartphone
    make_box("Finale_Table", (2.0, 1.2, 0.8), (0, 0, 0.4), mat=mats["steel_dark"], bevel=0.03)
    build_smartphone_and_charger(mats, (0, 0, 0.84), spec["start_frame"], spec["end_frame"])

    # Illuminated Malaysian neighbourhood -> commercial -> city skyline
    rng = random.Random(2026)
    for i in range(72):
        bx = rng.uniform(-75, 75)
        by = rng.uniform(10, 130)
        if abs(bx) < 6 and by < 14:
            continue
        dist = math.hypot(bx, by)
        h = rng.uniform(4.0, 9.0) if dist < 35 else rng.uniform(14.0, 48.0)
        w = rng.uniform(4.0, 9.5)
        make_box(f"CityBldg_{i}", (w, w, h), (bx, by, h * 0.5), mat=mats["steel_dark"], bevel=0.08)
        # Architectural illuminated floor bands (realistic city skyline windows)
        floors = max(2, int(h / 4.2))
        for fl in range(floors):
            fz = 2.0 + fl * 3.8
            if fz < h - 1.0:
                make_box(f"CityWin_{i}_{fl}", (w * 0.78, 0.12, 0.55), (bx, by - w * 0.505, fz), mat=mats["city_window"], bevel=0.0)

    # Subtle glowing cyan electrical grid connecting the city
    for gx in (-45, -15, 15, 45):
        make_curve_tube(f"CityGrid_X_{gx}", [(gx, 0, 0.35), (gx, 135, 0.35)], bevel_depth=0.14, mat=mats["energy_cyan"], resolution=2)
    for gy in (15, 45, 75, 105):
        make_curve_tube(f"CityGrid_Y_{gy}", [(-75, gy, 0.35), (75, gy, 0.35)], bevel_depth=0.14, mat=mats["energy_cyan"], resolution=2)


BUILDERS = {
    1: build_scene_01,
    2: build_scene_02,
    3: build_scene_03,
    4: build_scene_04,
    5: build_scene_05,
    6: build_scene_06,
    7: build_scene_07,
    8: build_scene_08,
    9: build_scene_09,
    10: build_scene_10,
    11: build_scene_11,
    12: build_scene_12,
    13: build_scene_13,
    14: build_scene_14,
}


def parse_args():
    argv = sys.argv
    if "--" in argv:
        argv = argv[argv.index("--") + 1 :]
    else:
        argv = []
    p = argparse.ArgumentParser()
    p.add_argument("--bundle", required=True)
    p.add_argument("--root", required=True)
    p.add_argument("--scene", type=int, default=None)
    return p.parse_args(argv)


def main():
    args = parse_args()
    with open(args.bundle, "r", encoding="utf-8") as f:
        bundle = json.load(f)

    cams_by_id = {c["scene_id"]: c for c in bundle["cameras"]}
    for spec in bundle["timeline"]:
        sid = int(spec["id"])
        if args.scene is not None and sid != args.scene:
            continue
        scene = reset_scene(spec)
        mats = build_material_library()
        BUILDERS[sid](scene, spec, bundle, mats)
        build_camera_rig(scene, cams_by_id[sid])

        out_dir = os.path.join(args.root, "scenes", spec["slug"])
        os.makedirs(out_dir, exist_ok=True)
        out_blend = os.path.join(out_dir, f"scene_{sid:02d}.blend")
        bpy.ops.wm.save_as_mainfile(filepath=out_blend)
        print(f"[build_project] Built Scene {sid:02d} ({spec['title']}) -> {out_blend}", flush=True)


if __name__ == "__main__":
    main()
