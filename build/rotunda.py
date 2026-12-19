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
_n = TERR.node_tree.nodes; _l = TERR.node_tree.links
_vo = _n.new("ShaderNodeTexVoronoi"); _vo.inputs["Scale"].default_value = 9.0
_tc = _n.new("ShaderNodeTexCoord"); _l.new(_tc.outputs["Object"], _vo.inputs["Vector"])
_ra = _n.new("ShaderNodeValToRGB"); _l.new(_vo.outputs["Color"], _ra.inputs[0])
_ra.color_ramp.elements[0].color = (0.02, 0.02, 0.025, 1); _ra.color_ramp.elements[1].color = (0.36, 0.33, 0.3, 1)
_l.new(_ra.outputs[0], _n["Principled BSDF"].inputs["Base Color"])
_n["Principled BSDF"].inputs["Roughness"].default_value = 0.06
_vp = _n.new("ShaderNodeTexNoise"); _vp.inputs["Scale"].default_value = 40; _l.new(_tc.outputs["Object"], _vp.inputs["Vector"])
GLASS = mat("glass", (0.9, 0.97, 1, 1), 0.02, 0.0, trans=1.0, ior=1.02)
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
    wp = add("cube", (math.cos(a2) * (R - 0.12), math.sin(a2) * (R - 0.12), 4.8), GLOW((0.12, 0.2, 0.45, 1), 0.35))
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
    # dark backdrop behind the specimen so glow reads (outward side)
    ux, uy = math.cos(a), math.sin(a)
    BD = mat("bd", (0.004, 0.005, 0.008, 1), 0.6)
    bd = add("cube", (x + ux * 0.85, y + uy * 0.85, z0 + 1.05), BD); bd.scale = (0.03, 0.95, 1.05); bd.rotation_euler.z = a
    if n == "Creature Machine":
        # translucent ribbed bell, oral arms, long glowing tentacles, plankton, 3 smaller lineage descendants
        def jelly(cx_, cy_, cz_, s_, hue):
            bm_ = mat("bio", (hue[0]*.3, hue[1]*.3, hue[2]*.3, 1), 0.15, trans=0.9, emit=hue, es=0.12)
            bell = add("uv_sphere", (cx_, cy_, cz_), bm_, radius=0.5 * s_, segments=48, ring_count=24)
            bell.scale.z = 0.62
            for k in range(16):  # radial ribs
                b = k * math.tau / 16
                rb = add("torus", (cx_, cy_, cz_), GLOW(hue, 2.5), major_radius=0.5 * s_, minor_radius=0.006 * s_ ** 0.5, major_segments=24, minor_segments=4)
                rb.scale.z = 0.62; rb.rotation_euler = (math.pi / 2, 0, b)
            add("torus", (cx_, cy_, cz_ - 0.02 * s_), GLOW(hue, 9.0), major_radius=0.49 * s_, minor_radius=0.02 * s_, major_segments=48, minor_segments=8)
            add("uv_sphere", (cx_, cy_, cz_ - 0.05 * s_), GLOW(hue, 10.0), radius=0.14 * s_)
            for k in range(26):
                b = k * math.tau / 26 + random.uniform(-.1, .1)
                r0 = 0.46 * s_
                pts = []
                L = random.uniform(0.7, 1.1) * s_
                for j in range(12):
                    t = j / 11
                    pts.append((cx_ + math.cos(b) * r0 * (1 - 0.35 * t) + math.sin(t * 9 + k) * 0.03 * s_,
                                cy_ + math.sin(b) * r0 * (1 - 0.35 * t) + math.cos(t * 7 + k) * 0.03 * s_,
                                cz_ - 0.05 * s_ - t * L))
                cu = bpy.data.curves.new("t", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = 0.004 * s_ ** 0.5; cu.bevel_resolution = 1
                sp = cu.splines.new("POLY"); sp.points.add(len(pts) - 1)
                for pt, v in zip(sp.points, pts): pt.co = (v[0], v[1], v[2], 1)
                co = bpy.data.objects.new("tent", cu); bpy.context.collection.objects.link(co); link(co, GLOW(hue, 2.2))
            for k in range(4):  # oral arms: thick frilly ribbons
                b = k * math.tau / 4 + 0.4
                pts = [(cx_ + math.cos(b) * 0.12 * s_ + math.sin(j) * 0.04 * s_, cy_ + math.sin(b) * 0.12 * s_, cz_ - 0.08 * s_ - j * 0.06 * s_) for j in range(10)]
                cu = bpy.data.curves.new("oa", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = 0.02 * s_; cu.bevel_resolution = 2
                sp = cu.splines.new("POLY"); sp.points.add(len(pts) - 1)
                for pt, v in zip(sp.points, pts): pt.co = (v[0], v[1], v[2], 1)
                co = bpy.data.objects.new("oa", cu); bpy.context.collection.objects.link(co); link(co, GLOW((hue[0], hue[1] * .8, hue[2], 1), 3.0))
            li_ = bpy.data.lights.new("jl", "POINT"); li_.energy = 40 * s_; li_.color = hue[:3]; li_.shadow_soft_size = 0.2
            lo_ = bpy.data.objects.new("jl", li_); lo_.location = (cx_, cy_, cz_ - 0.1); bpy.context.collection.objects.link(lo_)
        jelly(x, y, z0 + 1.45, 1.0, (0.1, 0.95, 0.85, 1))
        tx, ty = -math.sin(a), math.cos(a)
        jelly(x + tx * 0.62 - ux * 0.2, y + ty * 0.62 - uy * 0.2, z0 + 1.0, 0.32, (0.55, 0.3, 1.0, 1))
        jelly(x - tx * 0.6 - ux * 0.2, y - ty * 0.6 - uy * 0.2, z0 + 1.25, 0.26, (0.2, 0.6, 1.0, 1))
        jelly(x + tx * 0.2 - ux * 0.35, y + ty * 0.2 - uy * 0.35, z0 + 0.6, 0.2, (0.2, 1.0, 0.5, 1))
        for k in range(70):
            add("uv_sphere", (x + random.uniform(-.8, .8) * abs(ty) + random.uniform(-.8, .8) * abs(ty) * .0 + random.uniform(-.3, .3), y + random.uniform(-.8, .8) * abs(tx) + random.uniform(-.3, .3), z0 + random.uniform(.2, 2.0)), GLOW((0.5, 1.0, 0.9, 1), 12), radius=0.007)
    elif n == "Superfly":
        # darkfield PIV tunnel (axis tangent to the ring so it is seen in profile), laser sheet, seeding streaks, strobe-goggled fly
        em = bpy.data.objects.new("tun", None); bpy.context.collection.objects.link(em)
        em.location = (x, y, z0 + 1.0); em.rotation_euler.z = a + math.pi / 2
        def P(o): o.parent = em; return o
        DARK = mat("tund", (0.01, 0.01, 0.012, 1), 0.35, 0.8)
        tube = P(add("cylinder", (0, 0, 0), mat("tg", (0.8, 0.9, 1, 1), 0.02, trans=1.0), radius=0.4, depth=1.7, vertices=48, end_fill_type="NOTHING", rotation=(0, math.pi / 2, 0)))
        for sx in (-0.85, -0.55, 0.55, 0.85):
            P(add("torus", (sx, 0, 0), DARK if abs(sx) > 0.7 else BRASS, major_radius=0.42, minor_radius=0.03, major_segments=48, minor_segments=8, rotation=(0, math.pi / 2, 0)))
        for sx in (-0.92, 0.92):  # honeycomb/inlet end caps
            P(add("cylinder", (sx, 0, 0), DARK, radius=0.45, depth=0.12, vertices=48, rotation=(0, math.pi / 2, 0)))
        sheet = P(add("cube", (0, 0, 0), mat("lz", (1.0, 0.15, 0.1, 1), 0.3, emit=(1.0, 0.1, 0.05, 1), es=0.08, trans=0.0)))
        sheet.scale = (0.8, 0.0015, 0.36)
        # seeding streaks curving over/under the fly
        for k in range(70):
            zz = random.uniform(-0.33, 0.33); x0 = random.uniform(-0.75, 0.55)
            pts = []
            for j in range(8):
                xx = x0 + j * 0.04
                dz = 0.10 * math.exp(-((xx) ** 2) / 0.04) * (1 if zz > 0 else -1) * 0.8
                pts.append((xx, random.uniform(-0.01, 0.01), zz + dz))
            cu = bpy.data.curves.new("st", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = 0.0035; cu.bevel_resolution = 1
            sp = cu.splines.new("POLY"); sp.points.add(len(pts) - 1)
            for pt, v in zip(sp.points, pts): pt.co = (v[0], v[1], v[2], 1)
            co = bpy.data.objects.new("st", cu); bpy.context.collection.objects.link(co); co.parent = em
            link(co, GLOW((1.0, 0.8, 0.55, 1), 14))
        # fly (scaled up 3.2x for legibility), head toward -x (into the wind)
        FB = mat("flyb", (0.08, 0.06, 0.04, 1), 0.35, 0.0)
        FS = mat("flys", (0.35, 0.25, 0.1, 1), 0.3, 0.0)
        fs = 3.2
        def F(kind, loc, sc_, m, **kw):
            o = P(add(kind, (loc[0] * fs, loc[1] * fs, loc[2] * fs), m, **kw)); o.scale = tuple(v * fs for v in sc_); return o
        F("uv_sphere", (0.0, 0, 0), (0.055, 0.035, 0.035), FB, radius=1.0, segments=32, ring_count=16)        # thorax
        F("uv_sphere", (0.075, 0, -0.008), (0.075, 0.038, 0.036), FS, radius=1.0, segments=32, ring_count=16)  # abdomen
        for q in range(4):  # abdomen stripes
            F("torus", (0.04 + q * 0.03, 0, -0.006), (0.03, 0.03, 0.03), FB, major_radius=1.0, minor_radius=0.12, rotation=(0, math.pi / 2, 0)).scale = (0.036 * fs, 0.036 * fs, 0.036 * fs)
        F("uv_sphere", (-0.062, 0, 0.0), (0.03, 0.028, 0.028), FB, radius=1.0, segments=24, ring_count=12)    # head
        for s_ in (-1, 1):  # compound eyes
            F("uv_sphere", (-0.07, s_ * 0.018, 0.004), (0.02, 0.014, 0.02), mat("eye", (0.5, 0.02, 0.02, 1), 0.08), radius=1.0)
        gog = F("torus", (-0.07, 0, 0.004), (0.034, 0.034, 0.03), mat("gogf", (0.02, 0.02, 0.025, 1), 0.15, 0.9), major_radius=1.0, minor_radius=0.12, rotation=(math.pi / 2, 0, 0))
        gog.scale = (0.036 * fs, 0.036 * fs, 0.022 * fs)
        for s_ in (-1, 1):  # wraparound visor lenses + strobe LEDs
            F("uv_sphere", (-0.075, s_ * 0.022, 0.004), (0.018, 0.012, 0.016), mat("lens", (0.9, 0.35, 0.05, 1), 0.05, 0.5, emit=(1.0, 0.4, 0.05, 1), es=1.2), radius=1.0)
            F("uv_sphere", (-0.092, s_ * 0.026, 0.012), (0.004, 0.004, 0.004), GLOW((1, 0.9, 0.6, 1), 60), radius=1.0)
        WM = mat("wing", (0.85, 0.9, 1, 1), 0.05, trans=0.9, ior=1.3)
        for s_ in (-1, 1):
            w = F("uv_sphere", (0.02, s_ * 0.06, 0.03), (0.075, 0.032, 0.002), WM, radius=1.0, segments=32, ring_count=16)
            w.rotation_euler = (s_ * 0.25, -0.2, s_ * -0.35)
            for v in (-0.3, 0.0, 0.3):
                vein = F("cylinder", (0.02 + v * 0.05, s_ * 0.06, 0.031), (0.0007, 0.0007, 0.06), BRASS, radius=1.0, depth=1.0, vertices=6)
                vein.rotation_euler = (math.pi / 2 + s_ * 0.25, 0, s_ * 0.2)
            for k in range(3):  # legs
                for jj, sg in enumerate((1, -1)):
                    lg = F("cylinder", (-0.02 + k * 0.035, s_ * 0.026, -0.03), (0.0016, 0.0016, 0.032), FB, radius=1.0, depth=1.0, vertices=6)
                    lg.rotation_euler = (s_ * 0.5, 0.25 * (k - 1), 0)
        li_ = bpy.data.lights.new("fl", "POINT"); li_.energy = 60; li_.color = (1, 0.35, 0.2); li_.shadow_soft_size = 0.05
        lo_ = bpy.data.objects.new("fl", li_); lo_.location = (x, y, z0 + 1.0); bpy.context.collection.objects.link(lo_)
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
    g = add("cylinder", (cx, cy, 2.25), GLASS, radius=1.05, depth=2.2, vertices=6, rotation=(0, 0, a + math.pi / 6), end_fill_type="NOTHING")
    for k in range(6):
        b = a + math.pi / 6 + k * math.tau / 6
        add("cylinder", (cx + math.cos(b) * 1.05, cy + math.sin(b) * 1.05, 2.25), GOLD, radius=0.03, depth=2.25, vertices=8)
    add("cylinder", (cx, cy, 3.38), GOLD, radius=1.12, depth=0.08, vertices=6, rotation=(0, 0, a))
    diorama(i, (cx, cy), a)
    spot((cx, cy, 3.3), (1.0, 0.85, 0.65), 380, 1.2)

# camera
cam_d = bpy.data.cameras.new("c"); cam = bpy.data.objects.new("c", cam_d); bpy.context.collection.objects.link(cam); sc.camera = cam
cam_d.sensor_width = 36
if MODE == "wide":
    cam.location = (4.2, -6.4, 1.6); tgt = Vector((-1.0, 2.0, 3.6)); cam_d.lens = 14
elif MODE.startswith("dio:"):
    i = int(MODE[4:]); a = i * math.tau / 14 + math.tau / 28
    cam.location = (math.cos(a) * 5.4, math.sin(a) * 5.4, 2.35); tgt = Vector((math.cos(a) * VR, math.sin(a) * VR, 2.35)); cam_d.lens = 44 if i == 8 else 30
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
