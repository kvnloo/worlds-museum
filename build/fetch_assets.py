"""Fetch CC0 Poly Haven models (gltf + textures, 1k) and PBR texture sets into assets/ ."""
import json, os, sys, urllib.request

UA = {"User-Agent": "hermes-worlds-museum"}
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets")
MODELS = """wooden_bookshelf_worn wooden_display_shelves_01 vintage_cabinet_01 painted_wooden_cabinet drawer_cabinet
metal_office_desk vintage_grandfather_clock_01 mantel_clock_01 vintage_microscope vintage_telephone_wall_clock
antique_ceramic_vase_01 ceramic_vase_01 ceramic_vase_02 brass_vase_01 brass_vase_02 brass_candleholders
fancy_picture_frame_01 fancy_picture_frame_02 hanging_picture_frame_01 standing_picture_frame_01
book_encyclopedia_set_01 decorative_book_set_01 stationery_supplies tea_set_01 chess_set seadogs_compass
pocket_watch vintage_suitcase treasure_chest wooden_crate_01 vintage_oil_lamp desk_lamp_arm_01 Chandelier_02
carved_wooden_elephant marble_bust_01 bronze_whale_statue classic_laptop boombox cassette_player Camera_01
vintage_radio_transceiver vintage_video_camera wicker_basket_01 potted_plant_01 ornate_mirror_01 Lantern_01
ArmChair_01 WoodenTable_01 chinese_cabinet brass_pot_01 horse_statue_01""".split()
TEXTURES = """dark_wood brown_planks_03 wood_floor_deco leather_red_02 brass_pot_01 fabric_pattern_05 patterned_wood_floor
terrazzo_floor marble_01 black_marble wood_table_001 dark_wooden_planks wood_plank_wall painted_plaster_wall""".split()


def get(url):
    return json.load(urllib.request.urlopen(urllib.request.Request(url, headers=UA)))


def dl(url, dest):
    if os.path.exists(dest):
        return
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA)) as r, open(dest, "wb") as f:
        f.write(r.read())


def model(name, res="1k"):
    try:
        f = get(f"https://api.polyhaven.com/files/{name}")
        g = f["gltf"][res]["gltf"]
    except Exception as e:
        print("SKIP model", name, e)
        return
    base = os.path.join(ROOT, "models", name)
    dl(g["url"], os.path.join(base, os.path.basename(g["url"])))
    for rel, info in g.get("include", {}).items():
        dl(info["url"], os.path.join(base, rel))
    print("model", name)


def tex(name, res="1k"):
    try:
        f = get(f"https://api.polyhaven.com/files/{name}")
    except Exception as e:
        print("SKIP tex", name, e)
        return
    base = os.path.join(ROOT, "textures", name)
    n = 0
    for m in ("Diffuse", "nor_gl", "Rough", "arm", "Displacement"):
        try:
            u = f[m][res]["jpg"]["url"]
        except Exception:
            continue
        dl(u, os.path.join(base, f"{name}_{m}.jpg"))
        n += 1
    print("tex", name, n)


if __name__ == "__main__":
    for m in MODELS:
        model(m)
    for t in TEXTURES:
        tex(t)
