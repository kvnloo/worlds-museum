"""Time Spy rotunda: obsidian dome, gold ribs, terrazzo floor, oculus god-rays, ring of vitrines.
blender -b -P build/rotunda.py -- <out.png> [wide|vit:<i>|pano:<x>,<y>,<z>] [samples] [W H]
"""
import bpy, os, sys, math, random, bmesh
from mathutils import Vector

A = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "assets"))
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = argv[0] if argv else "/tmp/rot.png"
MODE = argv[1] if len(argv) > 1 else "wide"
SAMPLES = int(argv[2]) if len(argv) > 2 else 64
W, H = (int(argv[3]), int(argv[4])) if len(argv) > 4 else (1600, 900)
random.seed(11)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
wd = bpy.data.worlds.new("w"); sc.world = wd; wd.use_nodes = True
bgn = wd.node_tree.nodes["Background"]; bgn.inputs[0].default_value = (0.01, 0.015, 0.03, 1); bgn.inputs[1].default_value = 0.3


def mat(name, col, rough=0.5, metal=0.0, emit=None, es=0.0, trans=0.0, ior=1.45, tex=None, scale=1.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    b = n["Principled BSDF"]
    b.inputs["Base Color"].default_value = col; b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if trans:
        b.inputs["Transmission Weight"].default_value = trans; b.inputs["IOR"].default_value = ior
    if emit:
        b.inputs["Emission Color"].default_value = emit; b.inputs["Emission Strength"].default_value = es
    if tex:
        d = f"{A}/textures/{tex}/{tex}"
        tc = n.new("ShaderNodeTexCoord"); mp = n.new("ShaderNodeMapping")
        mp.inputs["Scale"].default_value = (scale,) * 3
        l.new(tc.outputs["Generated"] if False else tc.outputs["UV"], mp.inputs[0])
        for suffix, slot, cs in (("_Diffuse.jpg", "Base Color", "sRGB"), ("_Rough.jpg", "Roughness", "Non-Color")):
            if os.path.exists(d + suffix):
                t = n.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(d + suffix)
                t.image.colorspace_settings.name = cs
                l.new(mp.outputs[0], t.inputs[0]); l.new(t.outputs[0], b.inputs[slot])
    return m


OBS = mat("obsidian", (0.012, 0.014, 0.02, 1), 0.12, 0.2)
GOLD = mat("gold", (0.85, 0.62, 0.28, 1), 0.28, 1.0)
BRASS = mat("brass", (0.7, 0.5, 0.2, 1), 0.35, 1.0)
TERR = mat("terrazzo", (0.16, 0.16, 0.17, 1), 0.1, 0.0, tex=None, scale=3.0)
GLASS = mat("glass", (0.9, 0.97, 1, 1), 0.02, 0.0, trans=1.0)
PLINTH = mat("plinth", (0.8, 0.78, 0.74, 1), 0.2, 0.0, tex="marble_01", scale=1.0)
GLOW = lambda c, s: mat("glow", c, 0.3, emit=c, es=s)


def link(o, m):
    o.data.materials.clear(); o.data.materials.append(m); return o


def add(kind, loc=(0, 0, 0), m=None, **kw):
    getattr(bpy.ops.mesh, f"primitive_{kind}_add")(location=loc, **kw)
    o = bpy.context.active_object
    if m: link(o, m)
    return o


def smooth(o):
    bpy.ops.object.shade_smooth() if bpy.context.view_layer.objects.active == o else None
    return o


R = 12.0   # hall radius
HH = 9.0   # wall height

# floor: terrazzo disc + brass rings + inlay star
fl = add("circle", (0, 0, 0), TERR, radius=R, vertices=128, fill_type="NGON")
# UVs for circle default fine
for r, w in ((3.4, 0.05), (7.0, 0.07), (10.0, 0.05), (R - 0.12, 0.12)):
    ring = add("torus", (0, 0, 0.012), GOLD, major_radius=r, minor_radius=w, major_segments=128, minor_segments=8)
    ring.scale.z = 0.25
for i in range(16):  # radial brass inlays
    a = i * math.tau / 16
    bar = add("cube", (math.cos(a) * 6.9, math.sin(a) * 6.9, 0.01), GOLD)
    bar.scale = (3.3, 0.025, 0.006); bar.rotation_euler.z = a

# wall: obsidian cylinder (inside) with gold pilasters + windows
wall = add("cylinder", (0, 0, HH / 2), OBS, radius=R, depth=HH, vertices=96, end_fill_type="NOTHING")
bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.flip_normals(); bpy.ops.object.mode_set(mode="OBJECT")
for i in range(24):
    a = i * math.tau / 24
    p = add("cube", (math.cos(a) * (R - 0.25), math.sin(a) * (R - 0.25), HH / 2), GOLD)
    p.scale = (0.18, 0.28, HH / 2); p.rotation_euler.z = a
    # window between pilasters: emissive cool panel with mullions
    a2 = a + math.tau / 48
    wp = add("cube", (math.cos(a2) * (R - 0.12), math.sin(a2) * (R - 0.12), 4.8), GLOW((0.35, 0.5, 0.9, 1), 0.9))
    wp.scale = (0.03, 1.1, 2.2); wp.rotation_euler.z = a2
    for zz in (3.2, 4.8, 6.4):
        mb = add("cube", (math.cos(a2) * (R - 0.14), math.sin(a2) * (R - 0.14), zz), GOLD)
        mb.scale = (0.03, 1.15, 0.04); mb.rotation_euler.z = a2
for z in (0.5, 2.0, HH - 0.3):  # cornices
    c = add("torus", (0, 0, z), GOLD, major_radius=R - 0.1, minor_radius=0.12, major_segments=128, minor_segments=8)

# dome: half sphere with ribs and oculus
bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=96, v_segments=48, radius=R)
bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < 0.0 or (v.co.z / R) > 0.965], context="VERTS")
for f in bm.faces: f.normal_flip()
me = bpy.data.meshes.new("dome"); bm.to_mesh(me); bm.free()
dome = bpy.data.objects.new("dome", me); bpy.context.collection.objects.link(dome)
dome.scale.z = 0.62; dome.location.z = HH; link(dome, OBS)
for p in dome.data.polygons: p.use_smooth = True
for i in range(24):
    a = i * math.tau / 24
    rib = add("torus", (0, 0, HH), GOLD, major_radius=R - 0.05, minor_radius=0.07, major_segments=64, minor_segments=6)
    rib.scale.z = 0.62; rib.rotation_euler = (math.pi / 2, 0, a)
    # keep only the upper half visually: lower half is under HH inside wall anyway
for k in (0.35, 0.6, 0.8):  # latitudinal rings
    zr = HH + R * 0.62 * math.sin(k * math.pi / 2); rr = R * math.cos(k * math.pi / 2)
    add("torus", (0, 0, zr), GOLD, major_radius=rr, minor_radius=0.06, major_segments=96, minor_segments=6)
oc_z = HH + R * 0.62 * 0.965
add("torus", (0, 0, oc_z), GOLD, major_radius=R * 0.26, minor_radius=0.14, major_segments=64, minor_segments=8)

# sun through oculus + volume
sun = bpy.data.lights.new("sun", "SUN"); sun.energy = 4.0; sun.angle = 0.02; sun.color = (1.0, 0.88, 0.7)
so = bpy.data.objects.new("sun", sun); bpy.context.collection.objects.link(so)
so.rotation_euler = (math.radians(14), math.radians(8), math.radians(35))
cap = add("cylinder", (0, 0, oc_z + 1.2), None, radius=R * 0.26, depth=0.05, vertices=32)  # (sun passes oculus; cap casts nothing)
cap.hide_render = True
bpy.data.objects.remove(cap)
# haze cube
hz = add("cube", (0, 0, HH * 0.9), None); hz.scale = (R, R, HH * 1.0)
hm = bpy.data.materials.new("haze"); hm.use_nodes = True
nn = hm.node_tree.nodes; nn.clear()
vs = nn.new("ShaderNodeVolumeScatter"); vs.inputs["Density"].default_value = 0.012; vs.inputs["Anisotropy"].default_value = 0.55
vo = nn.new("ShaderNodeOutputMaterial"); hm.node_tree.links.new(vs.outputs[0], vo.inputs["Volume"])
hz.data.materials.append(hm); hz.display_type = "WIRE"

# central pillar vitrine: columnar glass case with brass frame + orrery
add("cylinder", (0, 0, 0.5), PLINTH, radius=2.2, depth=1.0, vertices=48)
add("cylinder", (0, 0, 1.05), GOLD, radius=2.3, depth=0.1, vertices=48)
cg = add("cylinder", (0, 0, 3.0), GLASS, radius=2.0, depth=3.8, vertices=48, end_fill_type="NOTHING")
for i in range(8):
    a = i * math.tau / 8
    add("cylinder", (math.cos(a) * 2.0, math.sin(a) * 2.0, 3.0), GOLD, radius=0.05, depth=3.9, vertices=8)
add("torus", (0, 0, 4.9), GOLD, major_radius=2.0, minor_radius=0.08, major_segments=48, minor_segments=8)
add("cone", (0, 0, 5.4), GOLD, radius1=2.1, radius2=0.2, depth=1.0, vertices=48)
core = add("uv_sphere", (0, 0, 2.7), GLOW((0.4, 0.75, 1.0, 1), 2.0), radius=0.7)
for rr, tilt in ((1.1, 0.4), (1.5, -0.6), (1.85, 0.9)):
    o = add("torus", (0, 0, 2.7), GOLD, major_radius=rr, minor_radius=0.025, major_segments=64, minor_segments=6)
    o.rotation_euler = (tilt, 0.2, 0)
    mo = add("uv_sphere", (rr * math.cos(tilt), 0, 2.7 + rr * math.sin(tilt) * 0.3), GOLD, radius=0.09)
pl = bpy.data.lights.new("core", "POINT"); pl.energy = 900; pl.color = (0.5, 0.8, 1.0)
plo = bpy.data.objects.new("core", pl); plo.location = (0, 0, 2.7); bpy.context.collection.objects.link(plo)

# ring of 14 wall vitrines with dioramas
EXH = ["God's Eye View", "Thalassa", "SmartCity", "Parr Residence", "ACE Twin", "Flooded Nave", "Tidelight",
       "Creature Machine", "Superfly", "Keyboard Workshop", "Cutaway Kitchen", "Quackles Cabinet", "Cold Orbits", "Aurum Desk"]
VR = 9.0


def spot(loc, col, e, size=1.0):
    li = bpy.data.lights.new("l", "AREA"); li.energy = e; li.color = col; li.size = size
    o = bpy.data.objects.new("l", li); o.location = loc; bpy.context.collection.objects.link(o)
    o.rotation_euler = (math.pi, 0, 0)
    return o


def diorama(i, c, a):
    x, y = c
    z0 = 1.15
    n = EXH[i]
    if n == "Creature Machine":  # bioluminescent specimen: translucent bell, tentacles, glowing core
        bell = add("uv_sphere", (x, y, z0 + 1.1), mat("bio", (0.2, 0.9, 0.8, 1), 0.1, trans=0.9, emit=(0.1, 0.9, 0.7, 1), es=1.5), radius=0.55)
        bell.scale.z = 0.7
        for k in range(14):
            b = k * math.tau / 14
            for j in range(4):
                add("uv_sphere", (x + math.cos(b) * (0.35 - j * 0.03) + 0.0, y + math.sin(b) * (0.35 - j * 0.03), z0 + 0.8 - j * 0.18),
                    GLOW((0.2, 1.0, 0.8, 1), 5.0), radius=0.03)
        add("uv_sphere", (x, y, z0 + 1.1), GLOW((0.4, 1.0, 0.7, 1), 9.0), radius=0.18)
    elif n == "Superfly":  # wind tunnel: dark tube, laser sheet, fly with goggles
        add("cylinder", (x, y, z0 + 0.9), mat("tun", (0.02, 0.02, 0.03, 1), 0.5), radius=0.5, depth=1.2, vertices=32, rotation=(0, math.pi / 2, a))
        sheet = add("cube", (x, y, z0 + 0.9), GLOW((1.0, 0.25, 0.2, 1), 3.0)); sheet.scale = (0.4, 0.5, 0.005); sheet.rotation_euler.z = a
        for k in range(40):
            add("uv_sphere", (x + random.uniform(-0.3, 0.3), y + random.uniform(-0.3, 0.3), z0 + 0.9 + random.uniform(-0.3, 0.3)), GLOW((1, 0.9, 0.7, 1), 8), radius=0.012)
        add("uv_sphere", (x, y, z0 + 0.9), mat("fly", (0.05, 0.04, 0.03, 1), 0.3), radius=0.07).scale = (1.5, 0.8, 0.8)
        add("uv_sphere", (x, y, z0 + 0.9), mat("gog", (0.9, 0.2, 0.1, 1), 0.1, emit=(1, .3, .1, 1), es=3), radius=0.05).scale = (0.6, 1.6, 0.7)
        for s in (-1, 1):
            wing = add("cube", (x - s * 0.12 * math.sin(a), y + s * 0.12 * math.cos(a), z0 + 0.95), GLASS); wing.scale = (0.09, 0.02, 0.01)
    elif "Kitchen" in n or "Keyboard" in n or "Quackles" in n or "Aurum" in n:
        add("cube", (x, y, z0 + 0.4), mat("wd", (0.25, 0.14, 0.06, 1), 0.4)).scale = (0.6, 0.4, 0.4)
        for k in range(6):
            add("cube", (x + (k - 2.5) * 0.1, y, z0 + 0.84), mat("kc", (0.8, 0.75, 0.6, 1), 0.3)).scale = (0.04, 0.05, 0.03)
        add("uv_sphere", (x, y, z0 + 1.3), BRASS, radius=0.18)
    else:  # world globes / terrain
        add("uv_sphere", (x, y, z0 + 0.95), mat("g" + str(i), (random.uniform(.1, .5), random.uniform(.3, .6), random.uniform(.3, .8), 1), 0.35, 0.1), radius=0.5)
        t = add("torus", (x, y, z0 + 0.95), GOLD, major_radius=0.75, minor_radius=0.015, major_segments=64, minor_segments=6)
        t.rotation_euler.x = 0.5
        add("uv_sphere", (x + 0.75, y, z0 + 1.2), GLOW((1, 0.9, 0.6, 1), 5), radius=0.06)


for i in range(14):
    a = i * math.tau / 14 + math.tau / 28
    cx, cy = math.cos(a) * VR, math.sin(a) * VR
    pl_ = add("cylinder", (cx, cy, 0.55), PLINTH, radius=1.15, depth=1.1, vertices=6, rotation=(0, 0, a))
    add("cylinder", (cx, cy, 1.12), GOLD, radius=1.2, depth=0.06, vertices=6, rotation=(0, 0, a))
    g = add("cylinder", (cx, cy, 2.25), GLASS, radius=1.05, depth=2.2, vertices=6, rotation=(0, 0, a), end_fill_type="NOTHING")
    for k in range(6):
        b = a + k * math.tau / 6
        add("cylinder", (cx + math.cos(b) * 1.05, cy + math.sin(b) * 1.05, 2.25), GOLD, radius=0.03, depth=2.25, vertices=8)
    add("cylinder", (cx, cy, 3.38), GOLD, radius=1.12, depth=0.08, vertices=6, rotation=(0, 0, a))
    diorama(i, (cx, cy), a)
    spot((cx, cy, 3.3), (1.0, 0.85, 0.65), 380, 1.2)

# camera
cam_d = bpy.data.cameras.new("c"); cam = bpy.data.objects.new("c", cam_d); bpy.context.collection.objects.link(cam); sc.camera = cam
cam_d.sensor_width = 36
if MODE == "wide":
    cam.location = (4.2, -6.4, 1.6); tgt = Vector((-1.0, 2.0, 3.6)); cam_d.lens = 14
elif MODE.startswith("vit:"):
    i = int(MODE[4:]); a = i * math.tau / 14 + math.tau / 28
    cam.location = (math.cos(a) * 5.8, math.sin(a) * 5.8, 1.9); tgt = Vector((math.cos(a) * VR, math.sin(a) * VR, 2.3)); cam_d.lens = 28
elif MODE.startswith("pano:"):
    x, y, z = [float(v) for v in MODE[5:].split(",")]
    cam.location = (x, y, z); cam_d.type = "PANO"
    tgt = Vector((x, y + 5, z))
d = tgt - cam.location
cam.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
if MODE.startswith("pano:"):
    cam.rotation_euler = (math.pi / 2, 0, 0)

sc.render.engine = "CYCLES"
pref = bpy.context.preferences.addons["cycles"].preferences
try:
    pref.compute_device_type = "METAL"; pref.get_devices()
    for d_ in pref.devices: d_.use = True
    sc.cycles.device = "GPU"
except Exception as e:
    print("GPU unavailable", e)
sc.cycles.samples = SAMPLES; sc.cycles.use_denoising = True; sc.cycles.denoiser = "OPENIMAGEDENOISE"
sc.cycles.max_bounces = 8; sc.cycles.volume_bounces = 2
if hasattr(cam_d, "panorama_type"): cam_d.panorama_type = "EQUIRECTANGULAR"
sc.render.resolution_x = W; sc.render.resolution_y = H
sc.view_settings.view_transform = "AgX"; sc.view_settings.exposure = float(os.environ.get("EXPO", "-0.2"))
sc.render.filepath = OUT; sc.render.image_settings.file_format = "PNG"
bpy.ops.render.render(write_still=True)
print("DONE", OUT)
