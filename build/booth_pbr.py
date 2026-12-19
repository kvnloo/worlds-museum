"""House-on-the-Rock collector booth, built from CC0 Poly Haven models + PBR textures.
blender -b -P build/booth_pbr.py -- <out.png> [wide|close|pano] [samples] [W H]
"""
import bpy, os, sys, math, random
from mathutils import Vector

A = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "assets"))
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = argv[0] if argv else "/tmp/booth.png"
MODE = argv[1] if len(argv) > 1 else "wide"
SAMPLES = int(argv[2]) if len(argv) > 2 else 96
W, H = (int(argv[3]), int(argv[4])) if len(argv) > 4 else (1600, 900)
random.seed(7)

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
nt = bpy.data.worlds.new("w"); sc.world = nt; nt.use_nodes = True
bg = nt.node_tree.nodes["Background"]; bg.inputs[0].default_value = (0.02, 0.012, 0.008, 1); bg.inputs[1].default_value = 0.4


def new_mat(name):
    m = bpy.data.materials.new(name); m.use_nodes = True
    return m, m.node_tree.nodes, m.node_tree.links


_texmats = {}


def pbr(tex, scale=1.0, tint=None, rough_mul=1.0, metal=0.0):
    key = (tex, scale, tint, rough_mul, metal)
    if key in _texmats:
        return _texmats[key]
    m, n, l = new_mat(f"{tex}_{len(_texmats)}")
    b = n["Principled BSDF"]
    d = f"{A}/textures/{tex}/{tex}"
    tc = n.new("ShaderNodeTexCoord"); mp = n.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (scale,) * 3
    l.new(tc.outputs["UV"], mp.inputs[0])

    def img(path, cs="sRGB"):
        t = n.new("ShaderNodeTexImage")
        t.image = bpy.data.images.load(path); t.image.colorspace_settings.name = cs
        l.new(mp.outputs[0], t.inputs[0]); return t
    if os.path.exists(d + "_Diffuse.jpg"):
        out = img(d + "_Diffuse.jpg").outputs[0]
    else:  # no albedo map: use tint as base colour, keep rough/normal maps
        b.inputs["Base Color"].default_value = tint or (0.5, 0.5, 0.5, 1)
        out = None
        tint = None
    if out is not None and tint:
        mx = n.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"
        mx.inputs[0].default_value = 1.0
        l.new(out, mx.inputs[6]); mx.inputs[7].default_value = tint; out = mx.outputs[2]
    if out is not None:
        l.new(out, b.inputs["Base Color"])
    if os.path.exists(d + "_Rough.jpg"):
        r = img(d + "_Rough.jpg", "Non-Color")
        if rough_mul != 1.0:
            mm = n.new("ShaderNodeMath"); mm.operation = "MULTIPLY"; mm.inputs[1].default_value = rough_mul
            l.new(r.outputs[0], mm.inputs[0]); l.new(mm.outputs[0], b.inputs["Roughness"])
        else:
            l.new(r.outputs[0], b.inputs["Roughness"])
    if os.path.exists(d + "_nor_gl.jpg"):
        nm = img(d + "_nor_gl.jpg", "Non-Color")
        nn = n.new("ShaderNodeNormalMap"); l.new(nm.outputs[0], nn.inputs["Color"]); l.new(nn.outputs[0], b.inputs["Normal"])
    b.inputs["Metallic"].default_value = metal
    _texmats[key] = m
    return m


def flat(name, col, rough=0.4, metal=0.0, emit=None, es=0.0):
    m, n, l = new_mat(name); b = n["Principled BSDF"]
    b.inputs["Base Color"].default_value = col; b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal
    if emit:
        b.inputs["Emission Color"].default_value = emit; b.inputs["Emission Strength"].default_value = es
    return m


def box_uv(o, scale=1.0):
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.cube_project(cube_size=1.0 / scale); bpy.ops.object.mode_set(mode="OBJECT")


def box(name, loc, dim, mat, bevel=0.01, uvscale=1.0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o = bpy.context.object; o.name = name; o.scale = dim
    bpy.ops.object.transform_apply(scale=True)
    if bevel:
        bv = o.modifiers.new("b", "BEVEL"); bv.width = bevel; bv.segments = 2
    box_uv(o, uvscale)
    o.data.materials.append(mat)
    return o


def place(name, x, y, z, rot=0.0, h=None, s=None, flip=False):
    """import gltf asset, bottom-centre at x,y,z; optional target height h (m) or scale s."""
    p = f"{A}/models/{name}/{name}_1k.gltf"
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=p)
    new = [o for o in bpy.data.objects if o not in before]
    meshes = [o for o in new if o.type == "MESH"]
    empties = [o for o in new if o.type != "MESH"]
    bpy.context.view_layer.update()
    bpy.ops.object.select_all(action="DESELECT")
    for o in meshes:
        mw = o.matrix_world.copy(); o.parent = None; o.matrix_world = mw
        o.select_set(True)
    bpy.context.view_layer.objects.active = meshes[0]
    bpy.ops.object.join()
    o = bpy.context.object
    for e in empties:
        try:
            bpy.data.objects.remove(e)
        except ReferenceError:
            pass
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    bb = [o.matrix_world @ Vector(c) for c in o.bound_box]
    mn = Vector((min(v.x for v in bb), min(v.y for v in bb), min(v.z for v in bb)))
    mx = Vector((max(v.x for v in bb), max(v.y for v in bb), max(v.z for v in bb)))
    ctr = Vector(((mn.x + mx.x) / 2, (mn.y + mx.y) / 2, mn.z))
    # move origin to bottom centre
    o.data.transform(__import__("mathutils").Matrix.Translation(-ctr))
    sc_ = s if s else ((h / (mx.z - mn.z)) if h else 1.0)
    o.scale = (sc_,) * 3
    o.rotation_euler = (0, 0, rot)
    o.location = (x, y, z)
    o.name = name
    return o


# ---------------------------------------------------------------- room
RW, RD, RH = 6.0, 5.2, 3.3
wood_wall = pbr("wood_plank_wall", 1.0, tint=(0.55, 0.38, 0.28, 1), rough_mul=1.0)
floor_m = pbr("dark_wooden_planks", 1.5, tint=(0.8, 0.6, 0.5, 1))
plaster = pbr("painted_plaster_wall", 1.0, tint=(0.07, 0.05, 0.035, 1))
walnut = pbr("dark_wood", 1.0, tint=(1, 0.8, 0.65, 1))
oak = pbr("brown_planks_03", 1.0, tint=(1, 0.85, 0.7, 1))
tabletop = pbr("wood_table_001", 1.0, tint=(0.8, 0.55, 0.4, 1))
leather_green = pbr("leather_red_02", 1.0, tint=(0.004, 0.022, 0.016, 1), rough_mul=1.15)
leather_tan = pbr("leather_red_02", 1.0, tint=(0.8, 0.45, 0.2, 1))
carpet = pbr("fabric_pattern_05", 1.2, tint=(0.1, 0.03, 0.025, 1))
brass = flat("brass", (0.85, 0.6, 0.25, 1), 0.28, 1.0)

box("floor", (0, RD / 2, -0.02), (RW, RD, 0.04), floor_m, 0, 1.0)
box("ceil", (0, RD / 2, RH), (RW, RD, 0.04), walnut, 0, 0.6)
box("back", (0, RD, RH / 2), (RW, 0.04, RH), wood_wall, 0, 0.5)
box("left", (-RW / 2, RD / 2, RH / 2), (0.04, RD, RH), plaster, 0, 0.5)
box("right", (RW / 2, RD / 2, RH / 2), (0.04, RD, RH), plaster, 0, 0.5)
box("front", (0, -0.1, RH / 2), (RW, 0.04, RH), plaster, 0, 0.5)
box("rug", (0.2, 1.9, 0.004), (3.6, 2.6, 0.01), carpet, 0.003, 0.8)
# wainscot / trim
box("crown", (0, RD - 0.07, RH - 0.1), (RW, 0.14, 0.2), walnut, 0.02, 0.6)
box("base", (0, RD - 0.05, 0.1), (RW, 0.1, 0.2), walnut, 0.02, 0.6)

# ---------------------------------------------------------------- built-in bookcase on back wall
bx0, bx1, by = -2.55, 2.55, RD - 0.3
shelf_z = [0.12, 0.62, 1.12, 1.62, 2.12, 2.62]
for sx, w in ((bx0 - 0.05, 0.1), (bx1 + 0.05, 0.1), (0, 0.1)):
    box("up", (sx, by, 1.4), (w, 0.55, 2.8), walnut, 0.012, 0.8)
for z in shelf_z + [2.82]:
    box("sh", (0, by, z), (bx1 - bx0 + 0.1, 0.55, 0.04), oak, 0.008, 0.8)
box("backboard", (0, RD - 0.03, 1.4), (bx1 - bx0, 0.02, 2.8), pbr("dark_wood", 0.6, tint=(0.5, 0.35, 0.25, 1)), 0, 0.5)

book_cols = [(0.16, 0.03, 0.025), (0.03, 0.09, 0.06), (0.04, 0.05, 0.12), (0.17, 0.09, 0.035), (0.07, 0.04, 0.025),
             (0.22, 0.16, 0.06), (0.11, 0.025, 0.06), (0.03, 0.03, 0.03)]
book_mats = [pbr("leather_red_02", 1.0, tint=(c[0], c[1], c[2], 1), rough_mul=0.9) for c in book_cols]
gold = flat("gilt", (0.8, 0.6, 0.2, 1), 0.3, 1.0)


def book_row(x0, x1, zbase, y=by):
    x = x0
    while x < x1 - 0.05:
        t = random.uniform(0.025, 0.06); hh = random.uniform(0.22, 0.38); d = random.uniform(0.2, 0.3)
        if x + t > x1:
            break
        lean = random.choice([0, 0, 0, 0, 0.12])
        o = box("bk", (x + t / 2, y, zbase + hh / 2 + 0.02), (t, d, hh), random.choice(book_mats), 0.004, 0.5)
        o.rotation_euler[1] = lean * random.choice([-1, 1])
        if random.random() < 0.6:  # gilt spine bands
            for dz in (-0.4, 0.35):
                box("band", (x + t / 2, y - d / 2 - 0.001, zbase + hh / 2 + 0.02 + dz * hh), (t * 1.02, 0.004, 0.012), gold, 0.001, 0.2)
        x += t + 0.002


# row structure: shelves z -> content kind
# left & right sections full of books with a few props; middle section curio shelves
def shelf_books(z):
    book_row(bx0 + 0.04, -1.0, z)
    book_row(1.0, bx1 - 0.04, z)


for z in (shelf_z[0], shelf_z[1], shelf_z[3], shelf_z[5]):
    shelf_books(z + 0.02)

# curio shelves in middle bay (x -1.0 .. 1.0)
props_mid = {
    shelf_z[1]: [("antique_ceramic_vase_01", -0.7, 0.30), ("marble_bust_01", -0.2, 0.34), ("mantel_clock_01", 0.3, None), ("ceramic_vase_01", 0.75, 0.32)],
    shelf_z[2]: [("brass_vase_02", -0.75, 0.36), ("tea_set_01", -0.15, None), ("chess_set", 0.55, None)],
    shelf_z[3]: [("vintage_microscope", -0.7, 0.33), ("seadogs_compass", -0.3, 0.12), ("bronze_whale_statue", 0.25, 0.30), ("carved_wooden_elephant", 0.7, 0.14)],
    shelf_z[4]: [("brass_vase_01", -0.75, 0.40), ("vintage_oil_lamp", -0.25, 0.42), ("ceramic_vase_02", 0.3, 0.33), ("horse_statue_01", 0.75, 0.3)],
    shelf_z[5]: [("mantel_clock_01", -0.5, None), ("brass_vase_02", 0.0, 0.34), ("antique_ceramic_vase_01", 0.6, 0.32)],
}
for z, items in props_mid.items():
    for name, x, hh in items:
        place(name, x, by, z + 0.02, rot=random.uniform(-0.5, 0.5), h=hh)
# shelf z index 2 / 4 books on sides too
for z in (shelf_z[2], shelf_z[4]):
    book_row(bx0 + 0.04, -1.0, z + 0.02)
    book_row(1.0, bx1 - 0.04, z + 0.02)
place("book_encyclopedia_set_01", -1.9, by, shelf_z[0] + 0.02, rot=0)

# framed art & mirror on side walls (hung)
for name, x, y, zc, rot, hh in (("fancy_picture_frame_02", -RW / 2 + 0.05, 2.0, 1.9, -math.pi / 2, 0.9),
                                ("fancy_picture_frame_01", -RW / 2 + 0.05, 3.3, 1.7, -math.pi / 2, 0.7),
                                ("hanging_picture_frame_01", RW / 2 - 0.05, 2.2, 1.7, math.pi / 2, 0.95),
                                ("ornate_mirror_01", RW / 2 - 0.05, 3.5, 1.8, math.pi / 2, 0.9)):
    o = place(name, x, y, 0, rot=rot, h=hh)
    o.location.z = zc

# side furniture
place("vintage_grandfather_clock_01", -2.5, 3.9, 0, rot=0.0, h=2.5)
place("chinese_cabinet", 2.45, 1.4, 0, rot=math.pi / 2, h=2.4)
place("drawer_cabinet", 2.5, 3.2, 0, rot=math.pi / 2, h=1.6)
place("treasure_chest", 1.6, 4.0, 0, rot=-0.2, h=0.55)
place("vintage_suitcase", -1.5, 4.0, 0.0, rot=0.15, s=0.7)
place("potted_plant_01", 2.5, 4.3, 0, h=1.5)
place("ArmChair_01", -1.9, 1.0, 0, rot=-0.6, h=1.0)
place("wicker_basket_01", 2.0, 4.15, 0, s=1.2)

# ---------------------------------------------------------------- desk (hero foreground)
DX, DY, DZ = 0.2, 2.1, 0.76
box("desktop", (DX, DY, DZ), (1.9, 0.9, 0.07), tabletop, 0.012, 1.0)
for lx in (-0.85, 0.85):
    for ly in (-0.38, 0.38):
        box("leg", (DX + lx, DY + ly, DZ / 2), (0.08, 0.08, DZ - 0.03), walnut, 0.01, 0.6)
box("apron", (DX, DY - 0.38, DZ - 0.1), (1.8, 0.04, 0.12), walnut, 0.008, 0.6)
box("drawerbox", (DX + 0.55, DY - 0.38, DZ - 0.17), (0.5, 0.05, 0.22), oak, 0.008, 0.6)
box("deskmat", (DX - 0.05, DY, DZ + 0.039), (1.55, 0.72, 0.006), leather_green, 0.002, 0.8)
box("mat_trim", (DX - 0.05, DY, DZ + 0.034), (1.58, 0.75, 0.002), brass, 0, 1)
top = DZ + 0.045
place("classic_laptop", DX - 0.5, DY + 0.18, top, rot=0.4, s=0.5)
place("stationery_supplies", DX + 0.5, DY - 0.15, top, rot=0.3, s=1.3)
place("vintage_oil_lamp", DX - 0.82, DY + 0.28, top, rot=0.0, h=0.55)
place("pocket_watch", DX + 0.12, DY - 0.2, top, rot=0.4, s=1.5)
place("standing_picture_frame_01", DX + 0.72, DY + 0.3, top, rot=2.9, s=1.4)
place("vintage_radio_transceiver", DX + 0.2, DY + 0.28, top, rot=3.3, s=0.8)
place("Camera_01", DX - 0.1, DY - 0.1, top, rot=0.8, s=1.6)
place("seadogs_compass", DX - 0.3, DY - 0.25, top, rot=0.3, s=1.3)
place("vintage_microscope", DX + 0.82, DY - 0.05, top, rot=3.9, h=0.4)
place("desk_lamp_arm_01", DX + 0.75, DY + 0.34, top, rot=3.6, s=0.7)
place("brass_pot_01", DX - 0.82, DY - 0.2, top, s=0.55)
place("tea_set_01", DX + 0.05, DY + 0.34, top, rot=3.14, s=0.5)
place("wooden_crate_01", DX + 1.3, DY + 0.1, 0, rot=0.3, s=0.55)

# keycap-style keyboard (bevelled keys on a wood bed) -> exhibit link to Keyboard Workshop
kb = box("kbbed", (DX - 0.15, DY - 0.17, top + 0.012), (0.44, 0.15, 0.024), walnut, 0.006, 1.0)
keym = pbr("dark_wood", 4.0, tint=(1.0, 0.95, 0.85, 1), rough_mul=0.8)
for r in range(4):
    for c in range(14):
        k = box("key", (DX - 0.15 - 0.2 + c * 0.0295, DY - 0.17 - 0.05 + r * 0.03, top + 0.032), (0.024, 0.024, 0.016), keym, 0.004, 3.0)

# ---------------------------------------------------------------- lights (practical, warm, low)
def pointlight(loc, watt, col=(1, 0.62, 0.3), r=0.06):
    bpy.ops.object.light_add(type="POINT", location=loc)
    l = bpy.context.object; l.data.energy = watt; l.data.color = col; l.data.shadow_soft_size = r
    return l


shade = flat("shade", (1, 0.5, 0.2, 1), 0.6, emit=(1, 0.55, 0.22, 1), es=6)
chand = place("Chandelier_02", 0.2, 2.1, 2.3, s=1.0)
chand.location.z = RH - 0.85
pointlight((0.2, 2.1, 2.55), 120, r=0.1)
pointlight((DX - 0.82, DY + 0.28, DZ + 0.55), 70, (1, 0.55, 0.25), 0.08)  # desk lamp glow
pointlight((DX + 0.75, DY + 0.3, top + 0.55), 25, (1, 0.7, 0.4), 0.05)
for z in shelf_z[1:]:
    pointlight((0, by - 0.1, z + 0.45), 10, (1, 0.65, 0.35), 0.04)
for x in (-2.0, 2.0):
    pointlight((x, by - 0.1, 1.5), 14, (1, 0.6, 0.3), 0.05)
pointlight((-2.7, 1.0, 2.5), 35, (1, 0.5, 0.2), 0.1)
pointlight((2.6, 1.0, 2.2), 25, (1, 0.5, 0.2), 0.1)
# cool moonlight fill through a tall window slit for contrast
bpy.ops.object.light_add(type="AREA", location=(-2.9, 2.5, 2.2)); a = bpy.context.object
a.data.energy = 60; a.data.color = (0.55, 0.7, 1.0); a.data.size = 1.2; a.rotation_euler = (0, math.radians(90), 0)

# lighting v2: lamp glow, haze, warm key + cool rim
def arealight(loc, e, col, size, rot):
    bpy.ops.object.light_add(type="AREA", location=loc); a = bpy.context.object
    a.data.energy = e; a.data.color = col; a.data.size = size; a.rotation_euler = rot
arealight((DX - 0.82, DY + 0.28, DZ + 0.62), 40, (1, 0.6, 0.28), 0.25, (math.radians(180), 0, 0))
arealight((0.2, 2.1, 2.35), 60, (1, 0.62, 0.3), 0.6, (0, 0, 0))
arealight((0.3, 0.2, 2.6), 45, (1, 0.68, 0.4), 2.0, (math.radians(20), 0, 0))
arealight((2.9, 3.6, 2.4), 80, (0.5, 0.65, 1.0), 1.0, (math.radians(60), 0, math.radians(120)))
vb = box("haze", (0, RD / 2, RH / 2), (RW - 0.1, RD - 0.1, RH - 0.1), flat("hz", (1, 1, 1, 1)), 0, 1)
hm = vb.data.materials[0]; hm.node_tree.nodes.clear()
vs = hm.node_tree.nodes.new("ShaderNodeVolumeScatter"); vs.inputs["Density"].default_value = 0.01; vs.inputs["Anisotropy"].default_value = 0.35
vo = hm.node_tree.nodes.new("ShaderNodeOutputMaterial"); hm.node_tree.links.new(vs.outputs[0], vo.inputs["Volume"])
# ---------------------------------------------------------------- camera
cam_d = bpy.data.cameras.new("c"); cam = bpy.data.objects.new("c", cam_d); sc.collection.objects.link(cam); sc.camera = cam
if MODE == "wide":
    cam.location = (0.35, -0.1, 1.5); tgt = Vector((-0.1, RD, 1.35)); cam_d.lens = 20
elif MODE == "close":
    cam.location = (0.05, 1.15, 1.22); tgt = Vector((0.35, 2.6, 0.85)); cam_d.lens = 32
elif MODE.startswith("pano"):
    cam.location = (0.2, 0.6, 1.5); cam_d.type = "PANO"; tgt = Vector((0.2, RD, 1.5))
if MODE.startswith("pano"):
    pass
d = tgt - cam.location
cam.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
cam_d.dof.use_dof = MODE == "close"
cam_d.dof.focus_distance = (tgt - cam.location).length; cam_d.dof.aperture_fstop = 4.0
cam_d.sensor_width = 36

# ---------------------------------------------------------------- render
for o in bpy.data.objects:
    if o.type == "MESH" and o.location.z < -20:
        bpy.data.objects.remove(o)
sc.render.engine = "CYCLES"
pref = bpy.context.preferences.addons["cycles"].preferences
try:
    pref.compute_device_type = "METAL"; pref.get_devices()
    for d_ in pref.devices:
        d_.use = True
    sc.cycles.device = "GPU"
except Exception as e:
    print("GPU unavailable", e)
sc.cycles.samples = SAMPLES; sc.cycles.use_denoising = True; sc.cycles.denoiser = "OPENIMAGEDENOISE"
sc.cycles.max_bounces = 8; sc.cycles.volume_bounces = 1
sc.render.resolution_x = W; sc.render.resolution_y = H
sc.view_settings.view_transform = "AgX"
sc.view_settings.exposure = float(os.environ.get("EXPO", "0.2"))
sc.render.filepath = OUT; sc.render.image_settings.file_format = "PNG"
bpy.ops.render.render(write_still=True)
print("DONE", OUT)
