import json, hashlib, pathlib, re
R = pathlib.Path(__file__).resolve().parents[1]


def test_pano_refs_exist():
    html = (R / "src/pano.html").read_text()
    refs = set(re.findall(r'baked/[\w.\-]+\.jpg', html))
    assert refs
    for r in refs:
        assert (R / "src" / r).is_file(), r


def test_gate_receipts():
    assert json.load(open(R / "rounds/r08/blowout_receipt.json"))["ok"] is True
    m = json.load(open(R / "rounds/r08/judges/manifest.json"))
    assert m["swapped_orders"] >= 2 and m["null_pair_result"] == "tie/tie"


def test_target_hash():
    t = json.load(open(R / ".dream-loop/TARGET.json"))
    assert hashlib.sha256((R / t["path"]).read_bytes()).hexdigest() == t["sha256"]
