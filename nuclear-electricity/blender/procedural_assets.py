"""High-detail procedural 3D machinery, electrical grid & Malaysian architectural builders for Blender 4.3."""
import math
import random
import bpy
import bmesh
from mathutils import Vector, Euler


def assign_mat(obj, mat):
    if obj.data is None:
        return
    if len(obj.data.materials) == 0:
        obj.data.materials.append(mat)
    else:
        obj.data.materials[0] = mat


def add_bevel(obj, width=0.03, segments=2):
    mod = obj.modifiers.new(name="Bevel", type="BEVEL")
    mod.width = width
    mod.segments = segments
    mod.limit_method = "ANGLE"
    return mod


def make_box(name, size, location=(0, 0, 0), rotation=(0, 0, 0), mat=None, bevel=0.02):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=location, rotation=rotation)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = size
    bpy.ops.object.transform_apply(scale=True)
    if bevel > 0:
        add_bevel(obj, width=bevel, segments=2)
    if mat:
        assign_mat(obj, mat)
    return obj


def make_cyl(name, radius, depth, location=(0, 0, 0), rotation=(0, 0, 0), verts=32, mat=None, smooth=True):
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=verts, radius=radius, depth=depth, location=location, rotation=rotation
    )
    obj = bpy.context.active_object
    obj.name = name
    if smooth:
        bpy.ops.object.shade_smooth()
    if mat:
        assign_mat(obj, mat)
    return obj


def make_curve_tube(name, points, bevel_depth=0.06, mat=None, resolution=6):
    curve_data = bpy.data.curves.new(name=name, type="CURVE")
    curve_data.dimensions = "3D"
    curve_data.bevel_depth = bevel_depth
    curve_data.bevel_resolution = resolution
    spline = curve_data.splines.new("POLY")
    spline.points.add(len(points) - 1)
    for i, pt in enumerate(points):
        spline.points[i].co = (pt[0], pt[1], pt[2], 1.0)
    obj = bpy.data.objects.new(name, curve_data)
    bpy.context.collection.objects.link(obj)
    if mat:
        assign_mat(obj, mat)
    return obj


def add_energy_thread(name, points, mat, start_frame, end_frame, radius=0.05):
    """Creates the signature animated Energy Thread with a travelling luminous pulse."""
    tube = make_curve_tube(name, points, bevel_depth=radius, mat=mat, resolution=6)
    # Travelling highlight sphere along curve points
    bpy.ops.mesh.primitive_uv_sphere_add(radius=radius * 2.4, segments=16, ring_count=12, location=points[0])
    pulse = bpy.context.active_object
    pulse.name = f"{name}_Pulse"
    bpy.ops.object.shade_smooth()
    assign_mat(pulse, mat)
    n = len(points)
    for idx, pt in enumerate(points):
        f = int(start_frame + (end_frame - start_frame) * (idx / max(n - 1, 1)))
        pulse.location = pt
        pulse.keyframe_insert(data_path="location", frame=f)
    return tube, pulse


def build_smartphone_and_charger(mats, origin=(0, 0, 0), start_frame=0, end_frame=899):
    """Beveled smartphone with 1% red/cyan OLED battery display and animated USB-C connector."""
    ox, oy, oz = origin
    # Matte metallic phone body
    body = make_box("Phone_Body", (0.78, 1.56, 0.08), (ox, oy, oz + 0.04), mat=mats["phone_body"], bevel=0.03)
    # Screen glass inset
    screen = make_box("Phone_Screen", (0.70, 1.44, 0.015), (ox, oy, oz + 0.082), mat=mats["steel_dark"], bevel=0.005)
    # Battery icon frame
    make_box("Batt_Outline", (0.32, 0.56, 0.012), (ox, oy + 0.05, oz + 0.09), mat=mats["steam_silver"], bevel=0.004)
    # Battery 1% bar (red -> cyan after click)
    bar = make_box("Batt_Level", (0.26, 0.08, 0.014), (ox, oy - 0.16, oz + 0.095), mat=mats["energy_red"], bevel=0.003)
    bar.scale = (1.0, 1.0, 1.0)
    bar.keyframe_insert(data_path="scale", frame=start_frame + 120)
    bar.scale = (1.0, 4.2, 1.0)
    bar.keyframe_insert(data_path="scale", frame=min(end_frame, start_frame + 360))

    # USB-C Connector approaching and clicking into bottom port
    plug = make_box("USBC_Plug", (0.14, 0.28, 0.065), (ox, oy - 1.35, oz + 0.04), mat=mats["steel"], bevel=0.012)
    plug.keyframe_insert(data_path="location", frame=start_frame)
    plug.location = (ox, oy - 0.88, oz + 0.04)
    plug.keyframe_insert(data_path="location", frame=start_frame + 140)

    # Cable curve
    pts = [(ox, oy - 0.92 - i * 0.28, oz + 0.035 + math.sin(i * 0.4) * 0.02) for i in range(12)]
    make_curve_tube("Charging_Cable", pts, bevel_depth=0.032, mat=mats["cable_dark"])
    add_energy_thread("Phone_EnergyThread", list(reversed(pts)), mats["energy_cyan"], start_frame + 150, end_frame, radius=0.018)
    return body


def build_cooling_tower(name, location, height, base_r, throat_r, top_r, mats):
    """Genuine hyperbolic natural-draft cooling tower with base support columns and steam plume."""
    bm = bmesh.new()
    rings = 24
    segs = 36
    ring_verts = []
    for i in range(rings + 1):
        t = i / rings
        z = t * height
        # Hyperbolic waist at 72% height
        u = (t - 0.72) / 0.72
        r = throat_r + (base_r - throat_r) * (u * u) if t < 0.72 else throat_r + (top_r - throat_r) * ((t - 0.72) / 0.28) ** 2
        row = []
        for s in range(segs):
            ang = (2.0 * math.pi * s) / segs
            v = bm.verts.new((r * math.cos(ang), r * math.sin(ang), z))
            row.append(v)
        ring_verts.append(row)
    for i in range(rings):
        for s in range(segs):
            s2 = (s + 1) % segs
            bm.faces.new((ring_verts[i][s], ring_verts[i][s2], ring_verts[i + 1][s2], ring_verts[i + 1][s]))
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    obj.location = location
    bpy.context.collection.objects.link(obj)
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    bpy.ops.object.shade_smooth()
    solid = obj.modifiers.new("Solidify", type="SOLIDIFY")
    solid.thickness = 0.45
    assign_mat(obj, mats["concrete"])

    # Soft rising water vapour plume (clean white water vapour, never smoke)
    for k in range(5):
        bpy.ops.mesh.primitive_ico_sphere_add(
            subdivisions=3,
            radius=top_r * (0.55 + k * 0.22),
            location=(location[0] + k * 1.4, location[1] + k * 0.6, location[2] + height + 2.5 + k * 4.2),
        )
        plume = bpy.context.active_object
        plume.name = f"{name}_Vapour_{k}"
        bpy.ops.object.shade_smooth()
        assign_mat(plume, mats["steam_silver"])
    return obj


def build_containment_dome(location, radius, cyl_h, mats):
    """Concrete PWR containment cylinder + hemispherical dome + vertical reinforcing buttresses."""
    x, y, z = location
    make_cyl("Reactor_Containment_Wall", radius, cyl_h, (x, y, z + cyl_h * 0.5), verts=48, mat=mats["concrete"])
    bpy.ops.mesh.primitive_uv_sphere_add(
        segments=48, ring_count=24, radius=radius, location=(x, y, z + cyl_h)
    )
    dome = bpy.context.active_object
    dome.name = "Reactor_Containment_Dome"
    bpy.ops.object.shade_smooth()
    assign_mat(dome, mats["concrete"])
    # Structural concrete buttresses
    for i in range(8):
        ang = i * (math.pi / 4.0)
        bx = x + (radius + 0.35) * math.cos(ang)
        by = y + (radius + 0.35) * math.sin(ang)
        make_box(f"Buttress_{i}", (0.7, 1.1, cyl_h), (bx, by, z + cyl_h * 0.5), (0, 0, ang), mat=mats["concrete"], bevel=0.05)
    # Accent steel ring collar
    make_cyl("Containment_Ring", radius + 0.35, 0.9, (x, y, z + cyl_h), verts=48, mat=mats["steel_dark"])


def build_lattice_tower(name, location, mats, height=26.5):
    """Procedural steel lattice transmission tower with 3-phase double-circuit crossarms & insulator strings."""
    x, y, z = location
    bm = bmesh.new()
    base_w = 3.2
    top_w = 0.85

    def add_strut(p1, p2, thick=0.11):
        v1 = Vector(p1)
        v2 = Vector(p2)
        diff = v2 - v1
        length = diff.length
        if length < 0.01:
            return
        mid = (v1 + v2) * 0.5
        rot = diff.to_track_quat("Z", "Y").to_matrix().to_4x4()
        mat_xform = bmesh.ops.create_cube(bm, size=1.0)
        for v in mat_xform["verts"]:
            v.co.x *= thick
            v.co.y *= thick
            v.co.z *= length
            v.co = (rot @ v.co) + mid

    levels = [0.0, 4.5, 9.0, 13.0, 17.5, 22.0, height]
    widths = [base_w, 2.5, 1.9, 1.5, 1.2, 0.95, 0.25]

    for i in range(len(levels) - 1):
        z0, z1 = levels[i], levels[i + 1]
        w0, w1 = widths[i], widths[i + 1]
        c0 = [(-w0, -w0, z0), (w0, -w0, z0), (w0, w0, z0), (-w0, w0, z0)]
        c1 = [(-w1, -w1, z1), (w1, -w1, z1), (w1, w1, z1), (-w1, w1, z1)]
        for k in range(4):
            k2 = (k + 1) % 4
            add_strut(c0[k], c1[k], 0.14)
            add_strut(c0[k], c0[k2], 0.09)
            add_strut(c0[k], c1[k2], 0.075)
            add_strut(c0[k2], c1[k], 0.075)

    # 3 double-circuit crossarms at z=13.0, 17.5, 22.0
    for z_arm, span in [(13.0, 4.7), (17.5, 5.7), (22.0, 4.7)]:
        add_strut((0, -span, z_arm), (0, span, z_arm), 0.14)
        add_strut((0, -span, z_arm), (0, -1.0, z_arm + 1.4), 0.10)
        add_strut((0, span, z_arm), (0, 1.0, z_arm + 1.4), 0.10)

    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    obj.location = (x, y, z)
    bpy.context.collection.objects.link(obj)
    assign_mat(obj, mats["steel"])

    # Porcelain hanging insulator strings at arm tips
    for z_arm, span in [(13.0, 4.5), (17.5, 5.5), (22.0, 4.5)]:
        for side in (-1, 1):
            make_cyl(
                f"{name}_Ins_{int(z_arm)}_{side}",
                0.16,
                1.2,
                (x, y + side * span, z + z_arm - 0.6),
                verts=12,
                mat=mats["porcelain"],
            )
    return obj


def build_tropical_terrain(mats, size=460.0, seed=42):
    """Rolling Malaysian hills with winding river and instanced tropical trees."""
    rng = random.Random(seed)
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=48, y_subdivisions=48, size=size, location=(0, 0, -1.5))
    terr = bpy.context.active_object
    terr.name = "Malaysian_Tropical_Terrain"
    for v in terr.data.vertices:
        wx, wy = v.co.x, v.co.y
        # Keep a valley along y=0 for river & corridor
        valley = math.exp(-((wy - 6.0 * math.sin(wx * 0.02)) ** 2) / 900.0)
        hills = (
            8.0 * math.sin(wx * 0.025) * math.cos(wy * 0.02)
            + 14.0 * max(0.0, abs(wy) / 90.0 - 0.25)
            - 4.5 * valley
        )
        v.co.z += hills
    bpy.ops.object.shade_smooth()
    assign_mat(terr, mats["terrain"])

    # Winding river plane
    river = make_box("Tropical_River", (size, 36.0, 0.2), (0, 2.0, -3.4), mat=mats["water"], bevel=0.0)

    # Scatter tropical canopies (oil palm / rainforest clusters) along flanks
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=2.6, location=(0, 0, -500))
    proto = bpy.context.active_object
    proto.name = "Canopy_Proto"
    bpy.ops.object.shade_smooth()
    assign_mat(proto, mats["foliage"])

    for i in range(95):
        tx = rng.uniform(-190, 190)
        ty = rng.choice([-1, 1]) * rng.uniform(16, 85)
        tz = max(0.0, 6.0 * math.sin(tx * 0.025) * math.cos(ty * 0.02) + 12.0 * max(0.0, abs(ty) / 90.0 - 0.25))
        tree = bpy.data.objects.new(f"TropicalTree_{i}", proto.data)
        tree.location = (tx, ty, tz + 1.5)
        s = rng.uniform(0.9, 2.4)
        tree.scale = (s, s, s * 0.75)
        bpy.context.collection.objects.link(tree)
    return terr, river


def build_power_transformer(name, location, mats, scale=1.0, cutaway=False):
    """Detailed HV power transformer with steel tank, ribbed radiator banks, conservator, core, copper coils & HV bushings."""
    ox, oy, oz = location
    s = scale
    # Steel tank (open cutaway front if requested — avoids dithered alpha noise)
    if cutaway:
        make_box(f"{name}_TankBack", (4.8 * s, 1.8 * s, 3.8 * s), (ox, oy + 0.9 * s, oz + 1.9 * s), mat=mats["tank_grey"], bevel=0.06 * s)
        make_box(f"{name}_TankFrameTop", (4.9 * s, 0.22 * s, 0.22 * s), (ox, oy - 1.45 * s, oz + 3.72 * s), mat=mats["steel"], bevel=0.02 * s)
        make_box(f"{name}_TankFrameBot", (4.9 * s, 0.22 * s, 0.22 * s), (ox, oy - 1.45 * s, oz + 0.12 * s), mat=mats["steel"], bevel=0.02 * s)
        # Laminated 3-limb silicon steel core
        for lx in (-1.35 * s, 0.0, 1.35 * s):
            make_box(f"{name}_CoreLimb_{lx:.1f}", (0.55 * s, 0.55 * s, 2.8 * s), (ox + lx, oy - 0.1 * s, oz + 1.85 * s), mat=mats["steel_dark"], bevel=0.02 * s)
            # Primary (inner) + Secondary (outer) copper windings
            make_cyl(f"{name}_CoilLV_{lx:.1f}", 0.44 * s, 2.1 * s, (ox + lx, oy - 0.1 * s, oz + 1.85 * s), verts=28, mat=mats["copper"])
            make_cyl(f"{name}_CoilHV_{lx:.1f}", 0.58 * s, 1.65 * s, (ox + lx, oy - 0.1 * s, oz + 1.85 * s), verts=28, mat=mats["copper"])
            bpy.ops.mesh.primitive_torus_add(major_radius=0.64 * s, minor_radius=0.045 * s, location=(ox + lx, oy - 0.1 * s, oz + 1.85 * s))
            assign_mat(bpy.context.active_object, mats["energy_amber"])
        make_box(f"{name}_CoreTop", (3.6 * s, 0.6 * s, 0.42 * s), (ox, oy - 0.1 * s, oz + 3.2 * s), mat=mats["steel_dark"], bevel=0.02 * s)
        make_box(f"{name}_CoreBot", (3.6 * s, 0.6 * s, 0.42 * s), (ox, oy - 0.1 * s, oz + 0.55 * s), mat=mats["steel_dark"], bevel=0.02 * s)
    else:
        make_box(f"{name}_Tank", (4.8 * s, 3.0 * s, 3.8 * s), (ox, oy, oz + 1.9 * s), mat=mats["tank_grey"], bevel=0.06 * s)

    # Ribbed cooling radiator fins on both sides
    for side in (-1, 1):
        for r in range(8):
            ry = oy - 1.1 * s + r * 0.32 * s
            make_box(
                f"{name}_Rad_{side}_{r}",
                (0.95 * s, 0.08 * s, 2.9 * s),
                (ox + side * 2.9 * s, ry, oz + 1.85 * s),
                mat=mats["steel"],
                bevel=0.01 * s,
            )

    # Cylindrical conservator tank on top
    make_cyl(
        f"{name}_Conservator",
        0.52 * s,
        3.6 * s,
        (ox, oy + 0.9 * s, oz + 4.8 * s),
        rotation=(0, math.pi / 2.0, 0),
        mat=mats["steel"],
    )

    # 3 High-Voltage Porcelain Bushings (275 kV) with shed discs
    for i, bx in enumerate((-1.4 * s, 0.0, 1.4 * s)):
        make_cyl(
            f"{name}_HVBushing_{i}",
            0.14 * s,
            2.6 * s,
            (ox + bx, oy - 0.3 * s, oz + 5.0 * s),
            rotation=(math.radians(-12), 0, 0),
            mat=mats["porcelain"],
        )
        for d in range(6):
            make_cyl(
                f"{name}_HVShed_{i}_{d}",
                0.28 * s,
                0.08 * s,
                (ox + bx, oy - 0.3 * s - d * 0.06 * s, oz + 4.1 * s + d * 0.35 * s),
                verts=20,
                mat=mats["porcelain"],
            )
        # Cyan terminal corona ring
        bpy.ops.mesh.primitive_torus_add(
            major_radius=0.34 * s,
            minor_radius=0.045 * s,
            location=(ox + bx, oy - 0.56 * s, oz + 6.25 * s),
        )
        ring = bpy.context.active_object
        ring.name = f"{name}_CoronaRing_{i}"
        assign_mat(ring, mats["chrome"])


def build_turbine_assembly(stages, mats, start_frame, end_frame):
    """Multi-stage steam turbine with rotating airfoil blades, shaft, cutaway casing & lower condenser."""
    # Master rotor empty so all stages spin smoothly together
    rotor = bpy.data.objects.new("Turbine_Rotor_Pivot", None)
    rotor.location = (0, 0, 1.6)
    bpy.context.collection.objects.link(rotor)

    # Main stepped chrome shaft
    shaft = make_cyl("Turbine_Shaft", 0.38, 12.5, (0, 0, 1.6), rotation=(0, math.pi / 2.0, 0), verts=36, mat=mats["chrome"])
    shaft.parent = rotor
    shaft.location = (0, 0, 0)

    # Build each expanding blade stage from Rust geometry spec
    for st in stages:
        x = st["x_pos"]
        r_hub = st["hub_radius"]
        r_tip = st["tip_radius"]
        n_blades = int(st["blade_count"])
        twist = math.radians(st["twist_deg"])

        disc = make_cyl(f"Stage_{st['stage_index']}_Hub", r_hub, 0.32, (x, 0, 0), rotation=(0, math.pi / 2.0, 0), verts=32, mat=mats["steel"])
        disc.parent = rotor

        blade_len = r_tip - r_hub
        for b in range(n_blades):
            ang = (2.0 * math.pi * b) / n_blades
            r_mid = r_hub + blade_len * 0.5
            by = r_mid * math.cos(ang)
            bz = r_mid * math.sin(ang)
            blade = make_box(
                f"Blade_S{st['stage_index']}_{b}",
                (0.22, 0.045, blade_len),
                (x, by, bz),
                rotation=(ang + math.pi / 2.0, twist, 0),
                mat=mats["chrome"] if st["stage_index"] % 2 == 0 else mats["steel"],
                bevel=0.008,
            )
            blade.parent = rotor

    # Animate rotor rotation with dramatic slow-motion -> full-speed ramp
    rotor.rotation_euler = (0, 0, 0)
    rotor.keyframe_insert(data_path="rotation_euler", frame=start_frame)
    rotor.rotation_euler = (math.radians(420), 0, 0)
    rotor.keyframe_insert(data_path="rotation_euler", frame=start_frame + 500)
    rotor.rotation_euler = (math.radians(5200), 0, 0)
    rotor.keyframe_insert(data_path="rotation_euler", frame=end_frame)

    # Lower half industrial cutaway casing
    make_box("Turbine_Base_Bed", (11.5, 5.4, 0.8), (0, 0, -1.2), mat=mats["steel_dark"], bevel=0.05)
    make_cyl("Turbine_Inlet_Pipe", 0.65, 3.6, (-5.2, 0, 3.6), mat=mats["steel"])
    # Bearing pedestals
    for bx in (-5.6, 5.6):
        make_box(f"Bearing_{bx}", (0.9, 1.6, 2.2), (bx, 0, 0.4), mat=mats["tank_grey"], bevel=0.05)

    # Condenser below turbine
    make_cyl("Steam_Condenser", 1.35, 6.5, (1.5, 0, -2.8), rotation=(0, math.pi / 2.0, 0), verts=32, mat=mats["cooling_turquoise"])

    # Steam & Mechanical Energy Thread
    pts = [(-5.2, 0, 3.6), (-4.0, 0, 2.2), (-1.5, 0.9, 2.0), (1.0, -1.1, 1.8), (3.5, 1.2, 1.6), (6.0, 0, 1.6)]
    add_energy_thread("Turbine_EnergyThread", pts, mats["energy_gold"], start_frame, end_frame, radius=0.08)


def build_synchronous_generator(field_lines, mats, start_frame, end_frame):
    """Detailed 3-phase synchronous generator with open cutaway stator, copper windings, spinning rotor & magnetic field curves."""
    # Structural end-frame rings (clean open cutaway, no dithered alpha noise)
    for rx in (-2.1, 2.1):
        bpy.ops.mesh.primitive_torus_add(
            major_radius=2.15,
            minor_radius=0.14,
            location=(rx, 0, 1.5),
            rotation=(0, math.pi / 2.0, 0),
        )
        assign_mat(bpy.context.active_object, mats["steel"])
    # Stator laminated core ring + 18 copper winding bars (back/bottom arc open toward camera)
    for i in range(18):
        ang = (2.0 * math.pi * i) / 18
        if math.cos(ang) < -0.35 and math.sin(ang) > -0.2:
            continue  # Open cutaway window facing camera (-Y)
        r = 1.65
        sy = r * math.cos(ang)
        sz = 1.5 + r * math.sin(ang)
        make_box(f"Stator_Tooth_{i}", (3.6, 0.24, 0.42), (0, sy, sz), rotation=(ang, 0, 0), mat=mats["steel_dark"], bevel=0.02)
        phase_mat = [mats["phase_a"], mats["phase_b"], mats["phase_c"]][i % 3]
        make_cyl(
            f"Stator_Copper_{i}",
            0.13,
            4.2,
            (0, (r - 0.18) * math.cos(ang), 1.5 + (r - 0.18) * math.sin(ang)),
            rotation=(0, math.pi / 2.0, 0),
            verts=16,
            mat=mats["copper"],
        )
        # End-winding glowing phase accent
        bpy.ops.mesh.primitive_torus_add(
            major_radius=0.22,
            minor_radius=0.04,
            location=(2.15, (r - 0.18) * math.cos(ang), 1.5 + (r - 0.18) * math.sin(ang)),
        )
        assign_mat(bpy.context.active_object, phase_mat)

    # Spinning salient-pole rotor
    rotor = bpy.data.objects.new("Gen_Rotor_Pivot", None)
    rotor.location = (0, 0, 1.5)
    bpy.context.collection.objects.link(rotor)

    core = make_cyl("Gen_Rotor_Core", 0.78, 3.8, (0, 0, 0), rotation=(0, math.pi / 2.0, 0), verts=32, mat=mats["chrome"])
    core.parent = rotor
    for p in range(4):
        ang = p * (math.pi / 2.0)
        pole = make_box(f"Rotor_Pole_{p}", (3.4, 0.48, 0.48), (0, 0.92 * math.cos(ang), 0.92 * math.sin(ang)), rotation=(ang, 0, 0), mat=mats["copper"], bevel=0.04)
        pole.parent = rotor

    # Animated magnetic field lines from Rust geometry spec
    for idx, fl in enumerate(field_lines):
        pts = [(pt[0], pt[1], pt[2]) for pt in fl["points"]]
        curve = make_curve_tube(f"MagField_{idx}", pts, bevel_depth=0.03, mat=mats["energy_cyan"], resolution=4)
        curve.parent = rotor

    rotor.rotation_euler = (0, 0, 0)
    rotor.keyframe_insert(data_path="rotation_euler", frame=start_frame)
    rotor.rotation_euler = (math.radians(1440), 0, 0)
    rotor.keyframe_insert(data_path="rotation_euler", frame=end_frame)

    # Floating 3-phase 120-degree sinusoidal ribbons extending from generator output
    for ph_idx, (phase_deg, pmat) in enumerate([(0, mats["phase_a"]), (120, mats["phase_b"]), (240, mats["phase_c"])]):
        wpts = []
        for s in range(48):
            u = s / 47.0
            wx = 2.6 + u * 5.2
            wy = 0.7 * math.sin(u * 4.0 * math.pi - math.radians(phase_deg))
            wz = 1.5 + (ph_idx - 1) * 0.55
            wpts.append((wx, wy, wz))
        make_curve_tube(f"ThreePhase_Wave_{ph_idx}", wpts, bevel_depth=0.045, mat=pmat, resolution=4)
