import bpy, os, sys, json
root = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "assets", "models"))
out = {}
for n in sorted(os.listdir(root)):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    p = os.path.join(root, n, n + "_1k.gltf")
    if not os.path.exists(p):
        continue
    bpy.ops.import_scene.gltf(filepath=p)
    from mathutils import Vector
    mn = Vector((1e9,) * 3); mx = Vector((-1e9,) * 3)
    for o in bpy.context.scene.objects:
        if o.type == "MESH":
            for c in o.bound_box:
                w = o.matrix_world @ Vector(c)
                mn = Vector(map(min, mn, w)); mx = Vector(map(max, mx, w))
    out[n] = [round(x, 3) for x in (mx - mn)] + [round(mn.z, 3)]
print("PROBE" + json.dumps(out))
