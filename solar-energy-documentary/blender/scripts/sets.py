import bpy as b, math, sys, os, json, time, random
from math import sin, cos, pi, sqrt, radians as rad
from mathutils import Vector as V
from pathlib import Path

R = Path.cwd() / "blender"
D = b.data
C = b.context
U = random.uniform


def rgb(h):
    return tuple((int(h[i : i + 2], 16) / 255) ** 2.2 for i in [0, 2, 4]) + (1.0,)


def mat(name, h, met=0, r=0.4, em=0, texture=None, scale=10):
    if name in D.materials:
        return D.materials[name]
    m = D.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    ns = nt.nodes
    link = nt.links.new
    bs = ns.get("Principled BSDF")
    q = bs.inputs
    q["Base Color"].default_value = rgb(h)
    q["Roughness"].default_value = r
    q["Metallic"].default_value = met
    if em:
        q["Emission Color"].default_value = rgb(h)
        q["Emission Strength"].default_value = em
    if texture:
        co = ns.new("ShaderNodeTexCoord")
        if texture.startswith("#"):
            t = ns.new("ShaderNodeTexNoise")
            t.inputs["Scale"].default_value = scale
            t.inputs["Detail"].default_value = 5
            link(co.outputs["Object"], t.inputs[0])
            cr = ns.new("ShaderNodeValToRGB")
            cr.color_ramp.elements[0].color = rgb(h)
            cr.color_ramp.elements[0].position = 0.32
            cr.color_ramp.elements[1].color = rgb(texture[1:])
            cr.color_ramp.elements[1].position = 0.7
            link(t.outputs[0], cr.inputs[0])
            link(cr.outputs[0], q[0])
        else:
            t = ns.new("ShaderNodeTexImage")
            t.image = D.images.load(str(R / "assets" / texture), check_existing=True)
            link(co.outputs["Generated"], t.inputs[0])
            link(t.outputs[0], q[0])
        bump = ns.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value = 0.2
        bump.inputs["Distance"].default_value = 0.0007
        link(t.outputs[0], bump.inputs["Height"])
        link(bump.outputs[0], q["Normal"])
    return m


def obj(n, d, p=(0, 0, 0)):
    o = D.objects.new(n, d)
    S.collection.objects.link(o)
    o.location = p
    return o


def mesh(n, vs, fs, m, p=(0, 0, 0)):
    d = D.meshes.new(n)
    d.from_pydata(vs, [], fs)
    d.update()
    if m:
        d.materials.append(m)
    return obj(n, d, p)


def primitive(n, p, dim, m, bev=0, rot=(0, 0, 0), sides=4):
    key = (dim, m.name, bev, sides)
    if key in cache:
        o = obj(n, cache[key], p)
    else:
        x, y, z = [i / 2 for i in dim]
        v = [
            (x * a, y * d, z * h)
            for h in (-1, 1)
            for a, d in (
                [(1, 1), (-1, 1), (-1, -1), (1, -1)]
                if sides == 4
                else [
                    (cos(i * 2 * pi / sides), sin(i * 2 * pi / sides))
                    for i in range(sides)
                ]
            )
        ]
        f = [tuple(range(sides))[::-1], tuple(range(sides, 2 * sides))] + [
            (i, (i + 1) % sides, (i + 1) % sides + sides, i + sides)
            for i in range(sides)
        ]
        o = mesh(n, v, f, m, p)
        cache[key] = o.data
        if sides > 10:
            for poly in o.data.polygons[2:]:
                poly.use_smooth = True
    o.rotation_euler = rot
    if bev:
        a = o.modifiers.new("Rolled edge", "BEVEL")
        a.width = bev
        a.segments = 4
        a.harden_normals = True
        o.modifiers.new("Surface", "WEIGHTED_NORMAL")
    return o


box = primitive


def cyl(n, p, r, h, m, be=0, rot=(0, 0, 0), s=32):
    return box(n, p, (r * 2, r * 2, h), m, be, rot, s)


def rod(p, q, r, m, n="Metalwork", s=8):
    a = V(p)
    d = V(q) - a
    return cyl(n, a + d / 2, r, d.length, m, 0, d.to_track_quat("Z", "Y").to_euler(), s)


def cable(ps, r, m, n="Cable", smooth=True):
    d = D.curves.new(n, "CURVE")
    d.dimensions = "3D"
    d.bevel_depth = r
    d.bevel_resolution = 3
    d.resolution_u = 16
    l = d.splines.new("BEZIER" if smooth else "POLY")
    if smooth:
        l.bezier_points.add(len(ps) - 1)
        for a, p in zip(l.bezier_points, ps):
            a.co = p
            a.handle_left_type = a.handle_right_type = "AUTO"
    else:
        l.points.add(len(ps) - 1)
        for a, p in zip(l.points, ps):
            a.co = (*p, 1)
    d.materials.append(m)
    return obj(n, d)


def point(o, t):
    o.rotation_euler = (V(t) - o.location).to_track_quat("-Z", "Y").to_euler()


def camera(p, t, l=48, ap=0, ortho=0):
    c = obj("Camera", D.cameras.new("Cine"), p)
    S.camera = c
    point(c, t)
    c.data.lens = l
    c.data.clip_start = 0.001
    c.data.clip_end = 5000
    if ap:
        c.data.dof.use_dof = True
        c.data.dof.focus_distance = (V(p) - V(t)).length
        c.data.dof.aperture_fstop = ap
    if ortho:
        c.data.type = "ORTHO"
        c.data.ortho_scale = ortho
    return c


def light(p, t, pow, size, h="fff3dd", kind="AREA"):
    a = obj(kind, D.lights.new(kind, kind), p)
    a.data.energy = pow
    a.data.color = rgb(h)[:3]
    point(a, t)
    if kind == "SUN":
        a.data.angle = size
    else:
        a.data.shape = "DISK"
        a.data.size = size


def setup(name):
    global S, cache, steel, alu, black, white, cu, ground, grass, red, teal, glass, blue, warm
    random.seed(24)
    b.ops.wm.read_factory_settings(use_empty=True)
    S = C.scene
    S.name = name
    cache = {}
    S.render.engine = "CYCLES"
    S.render.fps = 60
    S.cycles.samples = int(os.getenv("SAMPLES", 6))
    S.cycles.max_bounces = 4
    S.cycles.diffuse_bounces = 2
    S.cycles.use_denoising = True
    S.cycles.sample_clamp_indirect = 4
    S.render.resolution_x = int(os.getenv("WIDTH", 1920))
    S.render.resolution_y = S.render.resolution_x * 9 // 16
    S.render.resolution_percentage = 100
    S.view_settings.view_transform = "AgX"
    S.view_settings.look = "AgX - Medium High Contrast"
    S.render.image_settings.file_format = "PNG"
    S.render.filepath = str(R / "plates" / f"{name}.png")
    S.render.image_settings.compression = 20
    world = D.worlds.new("Afternoon")
    S.world = world
    world.use_nodes = True
    nt = world.node_tree
    t = nt.nodes.new("ShaderNodeTexEnvironment")
    t.image = D.images.load(str(R / "assets" / "sky.hdr"))
    nt.links.new(t.outputs[0], nt.nodes.get("Background").inputs[0])
    nt.nodes.get("Background").inputs[1].default_value = 0.52
    steel = mat("Zinc", "899294", 0.72, 0.32, 0, "#B9BCBE", 12)
    alu = mat("Anodized", "d6d9dc", 0.83, 0.25)
    white = mat("Enamel", "e7e6de", 0.06, 0.33)
    black = mat("Rubber", "171b21", 0.04, 0.44)
    cu = mat("Copper", "e08341", 0.84, 0.22)
    ground = mat("Concrete", "807e78", 0, 0.8, 0, "#bcb7ac", 2)
    grass = mat("Grass", "384622", 0, 0.9, 0, "#98a756", 0.16)
    red = mat("Cable red", "bb3d20")
    teal = mat("Porcelain", "34505a", 0.1, 0.2)
    glass = mat("Glazing", "14283c", 0.48, 0.16)
    blue = mat("Blue", "1267a9", 0.45, 0.35)
    warm = mat("Sun", "ffbb5d", 0, 0.2, 4)


def sun():
    light((-5, 3, 4), (0, 0, 0), 4, 0.09, "ffdda7", "SUN")


def hills():
    for i in range(4):
        v = []
        f = []
        for j in range(291):
            a = j / 290 * 2 * pi
            r = 740 + 230 * i
            h = 40 + 35 * i + 20 * sin(a * 13 + i) + 16 * sin(19 * a + 3 * i) + U(-7, 7)
            v += [
                (r * cos(a), r * sin(a), h),
                (r * 0.77 * cos(a), r * 0.77 * sin(a), -9),
            ]
            if j:
                f += [(2 * j - 2, 2 * j - 1, 2 * j + 1, 2 * j)]
        mesh(
            "Rainforest",
            v,
            f,
            mat(
                "Canopy" + str(i),
                ["456042", "597362", "789388", "839994"][i],
                0,
                1,
                0.18 + i * 0.12,
            ),
        )


def instances(pts, parts, n):
    md = mesh(n, pts, [], None)
    group = D.collections.new(n + " assets")
    for o in parts:
        group.objects.link(o)
        S.collection.objects.unlink(o)
    tr = D.node_groups.new(n, "GeometryNodeTree")
    tr.interface.new_socket(
        name="Geometry", in_out="INPUT", socket_type="NodeSocketGeometry"
    )
    tr.interface.new_socket(
        name="Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry"
    )
    a = tr.nodes.new("NodeGroupInput")
    z = tr.nodes.new("NodeGroupOutput")
    c = tr.nodes.new("GeometryNodeCollectionInfo")
    c.inputs["Collection"].default_value = group
    ins = tr.nodes.new("GeometryNodeInstanceOnPoints")
    c.location = (-340, -200)
    a.location = (-330, 80)
    z.location = (320, 0)
    tr.links.new(a.outputs[0], ins.inputs[0])
    tr.links.new(c.outputs[0], ins.inputs["Instance"])
    tr.links.new(ins.outputs[0], z.inputs[0])
    md.modifiers.new(n, "NODES").node_group = tr


def panel(detailed):
    angle = 0.24
    parts = []

    def add(x, y, z, w, l, h, m):
        parts.append(
            box(
                "PV",
                (x, cos(angle) * y - sin(angle) * z, sin(angle) * y + cos(angle) * z),
                (w, l, h),
                m,
                0,
                (angle, 0, 0),
            )
        )

    add(0, 0, 0, 1.14, 2.32, 0.04, alu)
    add(0, 0, 0.021, 1.112, 2.292, 0.004, mat("Cell", "0e2140", 0.49, 0.16))
    if detailed:
        for i in range(-2, 3):
            add(0.185 * i, 0, 0.024, 0.003, 2.29, 0.0008, steel)
        for i in range(-11, 12):
            add(0, 0.0954 * i, 0.024, 1.11, 0.007 if i == 0 else 0.002, 0.0008, steel)
        for i in range(6):
            for j in range(6):
                add(
                    (i - 2.5) * 0.185 + (j - 2.5) * 0.03,
                    0,
                    0.024,
                    0.0008,
                    2.29,
                    0.0005,
                    alu,
                )
        for i in [-1, 1]:
            add(0, i * 0.68, -0.05, 1.16, 0.075, 0.06, steel)
            parts.append(
                box(
                    "Foundation",
                    (0, 0.66 * i, -0.68 + i * 0.079),
                    (0.06, 0.08, 1.3 + 0.16 * i),
                    steel,
                )
            )
    return parts


def farm(n):
    sun()
    landscape()
    grove()
    pts = json.load(open(R.parent / "data/site.json"))["positions"]
    for x in range(-5, 5):
        box("Service road", (x * 51.4 - 2.5, 0, 0.002), (3.8, 1000, 0.003), ground)
    for y in range(-5, 5):
        box("Cross lane", (0, y * 98 - 3, 0.004), (525, 4, 0.004), ground)
    near = [p for p in pts if abs(p[0]) < 26 and abs(p[1]) < 32]
    far = [p for p in pts if abs(p[0]) >= 26 or abs(p[1]) >= 32]
    instances(near, panel(True), "Detail rows")
    instances(far, panel(False), "Array")
    if n == "farm":
        camera((12, -0.8, 2.68), (10.2, 2.5, 1.3), 43, 7)
    if n == "macro":
        camera((11.8, 1.31, 1.57), (11.22, 2.2, 1.23), 68, 4)
    if n == "aerial":
        camera((80, -265, 170), (-49, 50, 0), 32)
    if n == "overhead":
        camera((139, -110, 360), (45, -40, 0), 48)
    if n == "horizon":
        camera((19, -45, 6), (-40, 120, 4), 58)


def render(n):
    setup(n)
    scenes[n](n)
    for im in D.images:
        if im.source == "FILE":
            im.filepath = "//../assets/" + Path(im.filepath).name
    C.preferences.filepaths.save_version = 0
    b.ops.wm.save_as_mainfile(
        filepath=str(R / "scenes" / f"{n}.blend"), compress=True, relative_remap=False
    )
    for im in D.images:
        if im.source == "FILE":
            im.filepath = str(R / "assets" / Path(im.filepath).name)
    b.ops.render.render(write_still=True)


scenes = dict.fromkeys("farm aerial macro overhead horizon".split(), farm)


# EXTRA
def hardware(n):
    studio()
    if n in ("socket", "adapter"):
        S.render.film_transparent = False
        plaster = mat("Plaster", "cebfaa", 0, 0.72, 0, "#e3d8c6", 58)
        box("Wall", (0, 0.42, 0), (60, 0.6, 40), plaster)
        box("Faceplate", (0, 0, 0), (8.6, 0.68, 8.6), white, 0.29)
        for a in [-1, 1]:
            cyl(
                "Fixing", (3.61 * a, -0.35, 0), 0.207, 0.056, alu, 0.024, (pi / 2, 0, 0)
            )
            box("Slot", (3.61 * a, -0.382, 0), (0.218, 0.008, 0.049), black)
        for x, z, w, h in [
            (0, 1.08, 0.45, 0.84),
            (-1.11, -0.82, 0.74, 0.47),
            (1.11, -0.82, 0.74, 0.47),
        ]:
            box("Shutter recess", (x, -0.337, z), (w, 0.028, h), black, 0.011)
        box("Switch surround", (2.41, -0.346, 2.44), (1.29, 0.134, 2.29), teal, 0.06)
        box(
            "Rocker",
            (2.41, -0.45, 2.44),
            (1.14, 0.285, 2.11),
            white,
            0.092,
            (0.1, 0, 0),
        )
        box("Indicator", (2.41, -0.707, 3.18), (0.66, 0.022, 0.084), red)
        if n == "adapter":
            box("Charger", (0, -2.79, -0.32), (4.28, 4.94, 4.5), white, 0.47)
            box("Plug base", (0, -0.56, -0.32), (4.24, 0.26, 4.44), white, 0.12)
            box("USB-C", (0, -5.26, -0.32), (1, 0.033, 0.42), black, 0.016)
            box("Plug", (0, -5.99, -0.32), (1.25, 1.7, 0.71), white, 0.236)
            cable(
                [(0, -6.7, -0.32), (0, -8, -0.5), (0.8, -10, -4), (2, -10, -11)],
                0.19,
                white,
            )
        camera((6.2, -18, 4), (0, -(2 if n == "adapter" else 0.35), 0.1), 48)
        return
    if n == "inverter":
        for a in [-1, 1]:
            box("Frame", (2 * a, 0.42, 2.49), (0.13, 1.35, 4.62), white, 0.04)
        for z in [0.2, 4.79]:
            box("Case", (0, 0.42, z), (4.12, 1.35, 0.12), white, 0.025)
        box("Bus", (0, 1.04, 2.52), (4.1, 0.13, 4.64), steel)
        for j in range(4):
            z = 0.38 + j * 1.09
            box("Shelf", (0, 0.38, z), (4, 1.26, 0.075), steel, 0.018)
            for i in range(8):
                x = (i - 3.5) * 0.43
                if j == 0:
                    box(
                        "DC switch",
                        (x, 0.19, z + 0.365),
                        (0.365, 0.66, 0.64),
                        white,
                        0.048,
                    )
                    box(
                        "Disconnect",
                        (x, -0.18, z + 0.368),
                        (0.25, 0.142, 0.24),
                        red,
                        0.025,
                    )
                    cable(
                        [(x, -0.16, z + 0.07), (x, -0.25, z - 0.1), (x, -0.26, 0)],
                        0.033,
                        black,
                    )
                elif j == 1:
                    cyl("Capacitor", (x, 0.16, z + 0.44), 0.185, 0.81, blue, 0.032)
                    cyl("End", (x, 0.16, z + 0.86), 0.16, 0.05, alu)
                elif j == 2:
                    box("IGBT", (x, 0.3, z + 0.42), (0.379, 0.41, 0.72), black, 0.036)
                    for l in range(6):
                        box(
                            "Fin",
                            (x - 0.159 + l * 0.062, 0.032, z + 0.42),
                            (0.023, 0.22, 0.68),
                            alu,
                        )
                else:
                    for l in range(9):
                        cyl(
                            "Filter",
                            (x, 0.33, z + 0.098 + l * 0.083),
                            0.193,
                            0.067,
                            cu,
                            0.018,
                        )
        camera((5, -13, 6.4), (0, 0, 2.48), ortho=10.7)
        return
    if n == "board":
        box("Enclosure", (0, 0.4, 0), (6, 0.82, 5.6), white, 0.17)
        box("Backplane", (0, -0.052, 0), (5.51, 0.2, 4.94), steel, 0.07)
        for z in [-1.06, 1.06]:
            box("DIN", (0, -0.22, z), (5.37, 0.32, 0.61), alu)
            for j in range(8):
                x = (j - 3.5) * 0.584
                box("Breaker", (x, -0.55, z), (0.566, 0.64, 1.6), white, 0.032)
                box("Cutout", (x, -0.889, z), (0.41, 0.055, 0.54), black)
                box(
                    "Lever",
                    (x, -1.015, z + 0.114),
                    (0.391, 0.297, 0.184),
                    red if j < 2 and z > 0 else teal,
                    0.034,
                )
                for a in [-1, 1]:
                    cyl(
                        "Terminal",
                        (x, -0.877, z + a * 0.56),
                        0.093,
                        0.03,
                        steel,
                        0,
                        (pi / 2, 0, 0),
                    )
                cable(
                    [
                        (x, -0.55, z + 0.75),
                        (x, -0.52, z + 0.93),
                        (x + 0.24, 0, z + 1.24),
                    ],
                    0.051,
                    red if j % 2 else blue,
                )
        camera((3, -13, 4.1), (0, 0, 0), ortho=11.8)
        return
    pcb = mat("FR4", "105d50", 0.32, 0.34)
    if n == "shell":
        box("PC enclosure", (0, 0, 0.14), (4.54, 4.4, 0.28), white, 0.12)
        for a in [-1, 1]:
            box("Wall", (0, a * 2.14, 0.6), (4.51, 0.118, 1.14), white, 0.05)
    elif n == "lid":
        box("Lid", (0, 0, 0), (4.6, 4.51, 0.39), white, 0.165)
        for x, y in [(0, 0.98), (-1.11, -0.64), (1.11, -0.64)]:
            box(
                "Type G pin",
                (x, y, 0.984),
                (0.407 if x == 0 else 0.64, 0.72 if x == 0 else 0.398, 1.85),
                alu if x else white,
                0.064,
            )
    elif n in ("pcb", "chip"):
        box("Board", (0, 0, 0), (4, 3.86, 0.14), pcb, 0.043)
        for i in range(150):
            x = U(-1.9, 1.9)
            y = U(-1.8, 1.8)
            box("Trace", (x, y, 0.071), (0.014, U(0.05, 0.25), 0.006), cu)
        for j in range(7):
            x = 1.74 - j * 0.54
            for y in [1.62, -1.62]:
                box("SMT", (x, y, 0.154), (0.39, 0.21, 0.16), black, 0.024)
                for a in [-0.176, 0.176]:
                    box("Solder", (x + a, y, 0.163), (0.065, 0.216, 0.16), steel, 0.012)
        for i in range(3):
            cyl("Cap", (-1.48, (i - 1) * 0.94, 0.644), 0.389, 1.13, black, 0.058)
            cyl("Cap seal", (-1.48, (i - 1) * 0.94, 1.21), 0.321, 0.02, alu)
        box("HF core", (-0.22, 0.44, 0.69), (1.34, 1.65, 1.26), black, 0.1)
        box(
            "Insulation",
            (-0.22, 0.44, 0.69),
            (1.43, 1.14, 1.33),
            mat("Tape", "f8ac2d"),
            0.101,
        )
        for i in range(2):
            cyl("Output", (1.24, i * 0.94 - 0.12, 0.48), 0.39, 0.81, blue, 0.05)
            cyl("Seal", (1.24, i * 0.94 - 0.12, 0.897), 0.343, 0.024, alu)
        box("PD", (-0.16, -1, 0.241), (1.12, 0.81, 0.33), black, 0.04)
        for i in range(12):
            for y in [-0.56, -1.43]:
                box("Pin", (i * 0.084 - 0.61, y, 0.154), (0.041, 0.24, 0.154), alu)
        box("USB-C", (1.44, -1.29, 0.35), (0.93, 1.22, 0.56), alu, 0.092)
        box("Receptacle", (1.44, -1.91, 0.35), (0.83, 0.026, 0.34), black)
    if n == "chip":
        camera((4, -7, 5), (0, 0, 0.49), 52, 5)
    else:
        camera((7, -10, 7.8), (0, 0, 0.2), ortho=13.4)


scenes.update(
    dict.fromkeys("adapter socket board inverter shell lid chip pcb".split(), hardware)
)


def landscape():
    box("Grassland", (0, 0, -0.225), (1750, 1750, 0.44), grass)
    for i in range(4):
        v = []
        f = []
        N = 1200
        L = 13
        col = ["394b30", "61736b", "90a09a", "b5beb9"][i]
        for j in range(N + 1):
            a = j / N * 2 * pi
            r = 780 + 215 * i
            h = (
                49
                + 38 * i
                + 24 * sin(a * 13 + i)
                + 15 * sin(19 * a + 3 * i)
                + 9 * sin(40 * a + 6 * i)
                + 4 * cos(a * 78)
                + U(-3, 3)
            )
            for k in range(L):
                w = r - 180 * k / L
                v.append(
                    (
                        w * cos(a),
                        w * sin(a),
                        h * (1 - (k / (L - 1)) ** 1.24)
                        + 15 * sin(a * 31 + k * 0.41)
                        - 18
                        + U(-4, 4),
                    )
                )
                z = len(v) - 1
                if j and k:
                    f.append((z, z - L, z - L - 1, z - 1))
        o = mesh(
            "Tropical foothills",
            v,
            f,
            mat(
                "Jungle" + str(i),
                col,
                0,
                1,
                0.3 + i * 0.16,
                "#" + ["65764a", "7c8b7e", "b3bcad", "ced5d2"][i],
                0.18,
            ),
        )
        for p in o.data.polygons:
            p.use_smooth = True


def palm(x, y, k):
    trunk = mat("Trunk", "584431", 0.03, 0.8)
    leaf = [
        mat("Palm" + str(i), v, 0, 0.62, 0.08)
        for i, v in enumerate(("305326", "59772b", "789031"))
    ]
    rod((x, y, 0), (x + 0.45 * k, y, 5.9 * k), 0.156 * k, trunk)
    for i in range(15):
        a = 2.4 * i
        v = []
        f = []
        L = 2 + i % 4 * 0.36
        for j in range(13):
            t = j / 12
            w = 0.38 * sin(pi * t) ** 0.64
            z = 5.8 + (0.3 + i % 4 * 0.23) * sin(t * pi) + (i % 3 - 0.87) * 1.4 * t
            for s in [-1, 0, 1]:
                v.append(
                    (
                        x + k * (0.45 + t * L * cos(a) + s * w * sin(a)),
                        y + k * (t * L * sin(a) - s * w * cos(a)),
                        k * (z - abs(s) * w * 0.66 + U(-0.05, 0.05)),
                    )
                )
            u = j * 3
            if j:
                f.extend([(u - 3, u - 2, u + 1, u), (u - 2, u - 1, u + 2, u + 1)])
        mesh("Palm", v, f, leaf[i % 3])


def grove():
    for i in range(3):
        parts = []
        bark = mat("Bark", "70584a")
        parts.append(cyl("Tree", (0, 0, 3.1), 0.27, 6.2, bark, s=7))
        for j in range(12):
            a, bx = U(-3, 3), U(-3, 3)
            z = 9 - 0.24 * (a * a + bx * bx) + U(-1, 1) + i
            b.ops.mesh.primitive_ico_sphere_add(
                subdivisions=2, radius=U(1.65, 2.9), location=(a, bx, z)
            )
            o = C.object
            o.data.materials.append(
                mat(
                    "Leaf" + str(j % 3),
                    ["344b23", "4b642b", "536d35"][j % 3],
                    0,
                    0.84,
                    0.1,
                    "#788846",
                    0.63,
                )
            )
            for p in o.data.vertices:
                p.co *= U(0.82, 1.18)
            parts.append(o)
        pts = []
        for j in range(1900):
            x = U(-450, 450)
            y = U(-650, 650)
            if abs(x) > 270 or abs(y) > 519:
                pts.append((x, y, U(-2, 0)))
        instances(pts, parts, "Forest" + str(i))


def tower(y):
    for i in range(10):
        z = i * 2.6
        w = 3.2 - i * 0.28
        w1 = w - 0.28
        for a in (-1, 1):
            for d in (-1, 1):
                p = (w * a, y + w * d, z)
                q = (w1 * a, y + w1 * d, z + 2.6)
                rod(p, q, 0.078, steel, s=4)
                rod(p, (-q[0], q[1], q[2]), 0.047, steel, s=4)
                rod(p, (q[0], y - w1 * d, q[2]), 0.047, steel, s=4)
                if a == 1:
                    rod(p, (-w, y + w * d, z), 0.055, steel, s=4)
                if d == 1:
                    rod(p, (a * w, y - w, z), 0.055, steel, s=4)
    for z in (16, 20.5, 25):
        for s in [-1, 1]:
            q = (s * 5.8, y, z)
            for j in (-1, 1):
                for h in [0, 1.95]:
                    rod((0.45 * s, y + 0.55 * j, z + h), q, 0.088, steel, s=4)
                    rod(
                        (0.85 * s, y + 0.55 * j, z + h),
                        (3.55 * s, y + 0.25 * j, z + (0.91 if h == 0 else 0)),
                        0.047,
                        steel,
                        s=4,
                    )
            rod(q, (5.8 * s, y, z - 2), 0.065, teal)
            for j in range(12):
                cyl(
                    "Insulator",
                    (5.8 * s, y, z - 0.15 * j - 0.18),
                    0.155,
                    0.075,
                    teal,
                    s=10,
                )
            if y < 600:
                cable(
                    [
                        (s * 5.8, y + t * 200, z - 2 - 7 * 4 * t * (1 - t))
                        for t in [j / 24 for j in range(25)]
                    ],
                    0.037,
                    black,
                    smooth=False,
                )


def road():
    box(
        "Tarmac",
        (0, 0, 0.018),
        (600, 7.6, 0.038),
        mat("Road", "424750", 0, 0.87, 0, "#606060", 3),
    )
    for a in range(-45, 45):
        box("Line", (a * 6, 0, 0.044), (2, 0.108, 0.01), white)
    for s in [-1, 1]:
        for y in [4, 4.48]:
            box("Drain", (0, y * s, 0.1), (600, 0.145, 0.2), ground)
        box("Line", (0, 3.41 * s, 0.046), (600, 0.12, 0.01), white)


def house(x, y, s=1):
    def B(p, d, m, a=0):
        box("Terrace", (x + p[0], y + p[1] * s, p[2]), d, m, 0, (a * s, 0, 0))

    roof = mat("Tile", "843c27", 0, 0.61, 0, "#bf764a", 4)
    cream = mat("Stucco", "ded3bc", 0, 0.8)
    B((0, 0, 3.03), (7.92, 8.2, 6.06), cream)
    B((0, -6, 0.105), (7.96, 4, 0.21), ground)
    for k in [-1, 1]:
        B((0, k * 2.43, 7.15), (8.06, 5.48, 0.2), roof, -k * 0.427)
        B((0, k * 2.43, 7.01), (8.07, 5.49, 0.15), white, -k * 0.427)
        for j in range(13):
            B(
                (0, k * (0.2 + j * 0.392), 8.285 - (0.2 + j * 0.392) * 0.456),
                (8.03, 0.08, 0.101),
                roof,
                -k * 0.427,
            )
    for k in [1.62, 4.66]:
        for j in (-2.0, 1.77):
            B((j, -4.12, k), (2.53, 0.17, 1.88), steel)
            B((j, -4.25, k), (2.34, 0.12, 1.68), glass)
            for a in [-0.76, 0, 0.76]:
                B((j + a, -4.32, k), (0.042, 0.045, 1.68), white)
    B((0, -6.13, 3.28), (7.96, 4.19, 0.28), white)
    B((0, -6.13, 3.46), (7.97, 4.2, 0.1), teal)
    for a in [-3.56, 3.56]:
        B((a, -7.89, 1.6), (0.27, 0.31, 3.2), white)
    B((0, -4.12, 1.36), (1.14, 0.35, 2.44), mat("Door", "633e27"))
    B((0, -7.88, 0.95), (7.5, 0.081, 0.12), steel)
    for a in range(32):
        B(((a - 15.5) * 0.212, -7.87, 0.71), (0.065, 0.08, 1.25), teal)


def car(x, y):
    m = random.choice([teal, white, red, steel])
    box("Car", (x, y, 0.71), (4.34, 1.81, 0.81), m, 0.26)
    box("Cabin", (x - 0.21, y, 1.19), (2.63, 1.68, 0.79), glass, 0.33)
    box("Roof", (x - 0.24, y, 1.56), (1.83, 1.44, 0.085), m, 0.04)
    for a in [-1, 1]:
        for d in [-1, 1]:
            cyl(
                "Tyre",
                (x + 1.41 * a, y + 0.855 * d, 0.388),
                0.34,
                0.254,
                black,
                0.05,
                (pi / 2, 0, 0),
            )
            cyl(
                "Wheel",
                (x + 1.41 * a, y + 0.987 * d, 0.388),
                0.214,
                0.025,
                alu,
                0.008,
                (pi / 2, 0, 0),
            )
            box(
                "Lamp",
                (x + a * 2.157, y + d * 0.535, 0.824),
                (0.055, 0.473, 0.18),
                red if a < 0 else white,
                0.025,
            )


def env(n):
    sun()
    landscape()
    grove()
    if n == "site":
        box(
            "Plot",
            (0, 0, 0.012),
            (518, 1000, 0.024),
            mat("Earth", "835739", 0, 1, 0, "#bf975e", 0.11),
        )
        camera((80, -265, 170), (-49, 50, 0), 32)
        return
    if n == "pylons":
        for y in range(-200, 601, 200):
            tower(y)
        for y in range(-4, 20):
            for x in [-1, 1]:
                palm(x * U(24, 58), y * 12, U(0.83, 1.5))
        box(
            "River", (0, 134, 0.01), (870, 27, 0.025), mat("River", "426774", 0.3, 0.18)
        )
        for j in range(-20, 20):
            house(j * 8, 232)
        camera((13, -31, 24), (-5, 37, 9), 39)
        return
    road()
    for s in [-1, 1]:
        for j in range(-6, 7):
            x = j * 8
            house(x, s * 15, s)
            if j % 2:
                palm(x + 2, s * 5.6, U(0.85, 1.39))
            if j % 3 == 1:
                car(x, s * 2.31)
            if n == "town":
                for k in range(2, 6):
                    house(x, s * 15 * k, s * (-1) ** k)
    if n == "town":
        camera((56, -62, 58), (-10, 10, 1), 42)
    elif n == "house":
        camera((4, -3, 3), (0, 10, 3.1), 29)
    else:
        camera((-19, -1, 2.41), (0, 4, 2.62), 31)


scenes.update(dict.fromkeys("pylons site town house street".split(), env))


def txt(s, p, size, m):
    d = D.curves.new(s, "FONT")
    d.body = s
    d.size = size
    d.align_x = d.align_y = "CENTER"
    d.materials.append(m)
    d.font = D.fonts.load("/usr/share/fonts/opentype/inter/Inter-Regular.otf")
    d.font.pack()
    return obj(s, d, p)


def desk(n):
    # 1 scene unit = 1 cm on this set
    sun()
    oak = mat("Walnut", "633114", 0, 0.39, 0, "wood.jpg")
    if n == "connector":
        S.render.film_transparent = True
        box("USB plug", (0, -8.26, 0.52), (0.846, 0.702, 0.253), alu, 0.091)
        for x in (-0.25, 0.25):
            box("Crimp", (x, -8.39, 0.646), (0.09, 0.105, 0.009), steel, 0.004)
        box("Sleeve", (0, -9.5, 0.52), (1.18, 1.80, 0.645), white, 0.16)
        cyl("Relief", (0, -10.64, 0.52), 0.275, 0.63, white, 0.045, (pi / 2, 0, 0))
        cable(
            [(0, -10.9, 0.52), (0, -12, 0.49), (-1, -16, 0.185), (-5, -21, 0.184)],
            0.18,
            white,
        )
    else:
        box("Writing desk", (0, 0, -1.8), (110, 65, 3.6), oak, 0.7)
        body = mat("Satin titanium", "91908c", 0.88, 0.26)
        box("Phone", (0, 0, 0.47), (7.56, 15.68, 0.87), body, 0.38)
        box("Bezel", (0, 0, 0.82), (7.5, 15.61, 0.23), black, 0.115)
        screen = mat("OLED", "080e18", 0.46, 0.19)
        box("Glass", (0, 0, 0.942), (7.24, 15.28, 0.066), screen, 0.032)
        txt("1%", (0, -1.2, 0.982), 1.32, mat("Ice", "f3f6ff", 0, 0.22, 2))
        box("Charge", (0, -2.4, 0.98), (2.3, 0.074, 0.014), teal, 0.006)
        box(
            "Low",
            (-1.11, -2.4, 0.99),
            (0.08, 0.075, 0.016),
            mat("Low", "ff4229", 0.1, 0.2, 3),
        )
        cyl("Selfie", (0, 7.28, 0.979), 0.17, 0.015, black)
        box("Port", (0, -7.839, 0.50), (0.94, 0.019, 0.318), black, 0.009)
        box("USB tongue", (0, -7.854, 0.5), (0.712, 0.022, 0.069), steel, 0.009)
        for i in (-1, 1):
            for j in range(6):
                cyl(
                    "Speaker",
                    (i * (1.65 + j * 0.26), -7.836, 0.51),
                    0.077,
                    0.02,
                    black,
                    0,
                    (pi / 2, 0, 0),
                )
            cyl(
                "Screw", (i * 0.974, -7.84, 0.5), 0.066, 0.019, steel, 0, (pi / 2, 0, 0)
            )
            box("RF", (i * 3.05, -7.84, 0.46), (0.095, 0.028, 0.55), teal)
        box("Volume", (-3.79, 2, 0.48), (0.14, 3, 0.23), alu, 0.058)
        for j in range(2):
            x = 20 + j
            z = 1 + j * 2
            box("Journal", (x, 9, z), (19, 26, 1.95), mat("Paper", "d4c6a8"), 0.2)
            for k in [-0.96, 0.96]:
                box(
                    "Binding",
                    (x, 9, z + k),
                    (19.5, 26.4, 0.13),
                    teal if j else red,
                    0.05,
                )
        cyl("Ceramic", (-13, 11, 4.2), 4.24, 8.4, white, 0.37)
        cyl("Coffee", (-13, 11, 8.365), 3.94, 0.062, mat("Coffee", "281407", 0.1, 0.16))
        cable([(-16.9, 11, 6.62), (-20, 11, 5), (-17, 11, 1.82)], 0.53, white)
        for y in range(-28, 38, 8):
            box("Blinds", (-36, y, 23), (0.86, 1.6, 60), white)
        box("Sill", (-38, 0, 1), (12, 118, 2), white)
        box("Wall", (0, 57, 4), (120, 2, 120), white)
        for j in range(5):
            box(
                "Pencil",
                (-11 + j * 0.22, -4, 0.44),
                (0.22, 0.22, 10),
                cu,
                0.025,
                (1.57, -0.28, 0),
            )
    if n in ["plug", "connector"]:
        camera((0, -19, 5.55), (0, -8.47, 0.48), 65, ortho=9.45)
    elif n == "room":
        camera((23, -32, 26), (0, -1, 1), 54, 2.8)
    else:
        camera((0, -14, 29), (0, -1.6, 0.91), 60, ortho=24)


def studio():
    S.render.film_transparent = True
    light((-4, -4, 7), (0, 0, 2), 530, 4)
    light((4, 1, 5), (0, 0, 1), 620, 2, "b5e1ff")


def unit(x=0, y=0, z=0):
    def B(p, d, m, be=0.014):
        return box("TX", V(p) + V((x, y, z)), d, m, be)

    def Y(p, r, h, m):
        return cyl("HV", V(p) + V((x, y, z)), r, h, m)

    gray = mat("Tank", "829491", 0.36, 0.38)
    B((0, 0, 0.21), (6.2, 4.4, 0.42), ground)
    B((0, 0, 1.92), (4.25, 2.15, 2.98), gray, 0.065)
    for h in [0.52, 3.37, 3.49]:
        B((0, 0, h), (4.48, 2.36, 0.09), steel)
    for a in [-1, 1]:
        for j in range(38):
            B(((j - 18.5) * 0.106, a * 1.39, 1.94), (0.043, 0.56, 2.25), gray, 0.006)
        for h in [0.77, 3.11]:
            B((0, 1.28 * a, h), (4, 0.19, 0.16), steel)
        for i in range(3):
            v = (i - 1) * 1.42
            w = 0.74 * a
            h = 1.4 if a < 0 else 0.82
            Y((v, w, 3.6), 0.23, 0.22, steel)
            Y((v, w, 3.7 + h * 0.5), 0.107, h, teal)
            for j in range(12):
                Y((v, w, 3.76 + j * h / 12), 0.186 - 0.0035 * j, 0.041, teal)
            Y((v, w, 3.79 + h), 0.071, 0.23, cu)
        for j in range(13):
            Y(((j - 6) * 0.343, 1.12 * a, 3.558), 0.042, 0.052, steel)
    B((2.36, -0.3, 1.79), (0.48, 1.06, 1.83), white)
    B((2.605, -0.34, 2.04), (0.018, 0.6, 0.34), black)
    cyl("Conservator", (x, y, z + 4.28), 0.333, 3.87, gray, 0.08, (0, pi / 2, 0))
    for a in (-1, 1):
        B((a * 1.54, 0, 3.83), (0.113, 0.36, 0.63), steel)


def winding():
    studio()
    for i in range(15):
        y = (i - 7) * 0.039
        for x in [-1.15, 1.15]:
            box("Lamination", (x, y, 1.65), (0.56, 0.033, 3.3), steel, 0.005)
        for z in [0.29, 3.02]:
            box("Yoke", (0, y, z), (1.74, 0.033, 0.55), steel, 0.004)
    for x, n in [(-1.15, 10), (1.15, 20)]:
        cyl("Pressboard", (x, 0, 1.64), 0.519, 2.08, mat("Pressboard", "985123"))
        for j in range(n):
            cyl(
                "Copper winding",
                (x, 0, 0.7 + (j + 0.5) * 1.86 / n),
                0.615,
                1.7 / n,
                cu,
                0.024,
                s=64,
            )
        for z in [0.74, 2.51]:
            rod((x, 0, z), (x, -1, z), 0.044, cu)
    camera((4, -12, 5.9), (0, 0, 1.66), ortho=7.3)


def tx(n):
    if n == "windings":
        return winding()
    sun()
    landscape()
    grove()
    box("Yard", (0, 10, 0.008), (64, 46, 0.016), ground)
    unit()
    for x in [-16, -8, 8, 16]:
        unit(x, 0)
    for x in range(-18, 22, 4):
        for y in [6, 10, 15]:
            box("Foot", (x, y, 0.23), (1.5, 1.4, 0.46), ground)
            cyl("Pedestal", (x, y, 1.46), 0.12, 2.1, steel)
            box("Breaker", (x, y, 2.41), (0.72, 0.82, 0.94), white, 0.06)
            cyl("Insulator", (x, y, 3.91), 0.15, 2.42, teal)
            for i in range(16):
                cyl("Skirt", (x, y, 3.02 + i * 0.125), 0.23, 0.049, teal)
            cyl("Cap", (x, y, 5.13), 0.21, 0.19, alu)
        rod((x, 6, 5.25), (x, 15, 5.25), 0.084, alu)
    for x in range(-22, 23, 11):
        for y in [5, 18]:
            box("Gantry", (x, y, 4.9), (0.22, 0.22, 9.8), steel)
    for y in [5, 18]:
        box("Bus support", (0, y, 9.82), (44, 0.22, 0.28), steel)
    for x in range(-18, 22, 4):
        cable([(x, 15, 5.2), (x, 17, 6), (x, 18, 9.72)], 0.039, steel)
    for i in range(3):
        x = (i - 1) * 1.42
        cable(
            [
                (x, 0.74, 4.69),
                (x, 2.5, 5.24),
                (i * 4 - 2, 4, 4.9),
                (i * 4 - 2, 6, 5.22),
            ],
            0.035,
            steel,
        )
    if n == "station":
        camera((21, -12, 13), (0, 7, 2.5), 40)
    elif n == "lineup":
        camera((22, 6.8, 4.2), (5, 9, 3.9), 60, 6)
    else:
        camera((7.1, -10.85, 5.56), (0, 0, 2.53), 46)


scenes.update(dict.fromkeys("room phone plug connector".split(), desk))
scenes.update(dict.fromkeys("transformer station lineup windings".split(), tx))
if __name__ == "__main__":
    for n in sys.argv[1:]:
        t = time.time()
        render(n)
        print("FINISHED", n, time.time() - t, flush=True)
