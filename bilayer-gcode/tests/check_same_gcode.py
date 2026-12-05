"""
Checks that index.html and bilayer_strip_biox.py write the same G-code.

Runs both generators on hand-picked edge cases and on random settings and compares the text
character for character. Needs Node.js and FullControl (pip install fullcontrol).

    python tests/check_same_gcode.py
"""
import copy
import importlib.util
import json
import random
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location("bs", ROOT / "bilayer_strip_biox.py")
bs = importlib.util.module_from_spec(spec)
spec.loader.exec_module(bs)

BASE = dict(
    mode="sample", shape="rect", length=30.0, width=5.0, diameter=20.0, pattern="lines",
    copiesX=1, copiesY=1, copyGap=3.0, layerHeight=0.2, firstLayerZ=0.2, lineWidth=0.5, infill=1.0, stagger=True,
    materials={m: dict(tool=t, speed=6.0, leadIn=40.0) for m, t in (("A", 0), ("B", 1), ("C", 2))},
    layers=[["A", 0], ["A", 90], ["B", 90], ["B", 0]], leadInOffset=4.0, leadInPitch=1.5, leadOut=3.0, wipe=5.0,
    center=[0.0, 0.0], travelSpeed=20.0, zSafe=10.0,
    startGcode="G21 ; mm\nG90 ; absolute coordinates\nM83 ; relative E (on pneumatic heads E only opens the valve)",
    endGcode="", comments=True, ladderMaterial="A", ladderSpeeds=[3, 4, 5, 6, 8, 10, 12], ladderLineLength=30.0, ladderPitch=2.5,
)


def python_gcode(c):
    """Set the script's module-level parameters from c and return its G-code."""
    bs.MODE, bs.SHAPE, bs.LENGTH, bs.WIDTH, bs.DIAMETER = c["mode"], c["shape"], c["length"], c["width"], c["diameter"]
    bs.PATTERN, bs.COPIES_X, bs.COPIES_Y, bs.COPY_GAP = c["pattern"], c["copiesX"], c["copiesY"], c["copyGap"]
    bs.LAYER_HEIGHT, bs.FIRST_LAYER_Z = c["layerHeight"], c["firstLayerZ"]
    bs.LINE_WIDTH, bs.INFILL, bs.STAGGER = c["lineWidth"], c["infill"], c["stagger"]
    bs.LINE_SPACING, bs.W = bs.LINE_WIDTH / bs.INFILL, bs.LINE_WIDTH
    bs.MATERIALS = {m: dict(tool=v["tool"], speed=v["speed"], lead_in=v["leadIn"]) for m, v in c["materials"].items()}
    bs.LAYERS = [tuple(l) for l in c["layers"]]
    bs.LEAD_IN_OFFSET, bs.LEAD_IN_PITCH, bs.LEAD_OUT, bs.WIPE = c["leadInOffset"], c["leadInPitch"], c["leadOut"], c["wipe"]
    bs.CENTER, bs.TRAVEL_SPEED, bs.Z_SAFE = tuple(c["center"]), c["travelSpeed"], c["zSafe"]
    bs.START_GCODE, bs.END_GCODE, bs.COMMENTS = c["startGcode"], c["endGcode"], c["comments"]
    bs.LADDER_MATERIAL, bs.LADDER_SPEEDS = c["ladderMaterial"], c["ladderSpeeds"]
    bs.LADDER_LINE_LENGTH, bs.LADDER_PITCH = c["ladderLineLength"], c["ladderPitch"]
    steps = bs.build_sample() if bs.MODE == "sample" else bs.build_speed_ladder()
    return bs.to_biox_gcode(steps)


def variant(**kw):
    c = copy.deepcopy(BASE)
    c.update(kw)
    return c


NAMED = {
    "defaults": variant(),
    "all along 2:2": variant(layers=[["A", 0]] * 2 + [["B", 0]] * 2),
    "0/90/0/90": variant(layers=[["A", 0], ["A", 90], ["B", 0], ["B", 90]]),
    "1:3": variant(layers=[["A", 0], ["B", 0], ["B", 0], ["B", 0]]),
    "B starts on a shifted 90 layer": variant(layers=[["A", 0], ["B", 90], ["B", 0]]),
    "infill 70": variant(infill=0.7),
    "infill 80, rounding ties": variant(infill=0.8),
    "no half-line shift": variant(stagger=False),
    "ABAB": variant(layers=[["A", 0], ["B", 90], ["A", 90], ["B", 0]]),
    "three materials": variant(layers=[["A", 0], ["B", 90], ["C", 0]],
                               materials={"A": dict(tool=0, speed=5.5, leadIn=60.0), "B": dict(tool=1, speed=7.0, leadIn=25.0),
                                          "C": dict(tool=2, speed=4.0, leadIn=100.0)}),
    "centre on exact rounding ties": variant(center=[0.3125, -0.8125]),
    "comments off": variant(comments=False),
    "start/end G-code with blank line": variant(endGcode="M84\nG4 P1000 ; wait", startGcode="G21\n\n; header\nG90"),
    "odd sizes": variant(length=25.3, width=7.1, lineWidth=0.41, layerHeight=0.15, firstLayerZ=0.12),
    "disc": variant(shape="disc"),
    "disc, no half-line shift, 0/90/0/90": variant(shape="disc", stagger=False, layers=[["A", 0], ["A", 90], ["B", 0], ["B", 90]]),
    "small disc, odd line": variant(shape="disc", diameter=6.3, lineWidth=0.41, infill=0.8),
    "gyroid strip": variant(pattern="gyroid", infill=0.5),
    "gyroid strip, 100 %": variant(pattern="gyroid"),
    "gyroid, many layers": variant(pattern="gyroid", infill=0.6, layers=[["A", 0]] * 6 + [["B", 0]] * 6, width=8.0),
    "gyroid disc": variant(shape="disc", pattern="gyroid", infill=0.5),
    "gyroid disc, odd sizes": variant(shape="disc", pattern="gyroid", diameter=13.7, infill=0.43, layerHeight=0.15, lineWidth=0.37),
    "3 copies in a row": variant(copiesX=3),
    "2 x 3 copies, gap 0": variant(copiesX=2, copiesY=3, copyGap=0.0),
    "4 discs, gyroid, three materials": variant(shape="disc", pattern="gyroid", infill=0.6, copiesX=2, copiesY=2, diameter=12.0,
                                                layers=[["A", 0], ["B", 90], ["C", 0]], center=[3.3, -1.7]),
    "copies, comments off": variant(copiesX=2, copiesY=2, comments=False),
    "speed ladder": variant(mode="speed_ladder"),
    "speed ladder, custom": variant(mode="speed_ladder", ladderSpeeds=[4.5, 7, 9.25], ladderPitch=3.0, ladderLineLength=20.0,
                                    center=[5.0, -7.5], comments=False, ladderMaterial="B"),
}


def random_settings(rnd):
    c = copy.deepcopy(BASE)
    c["length"] = round(rnd.uniform(6, 45), rnd.choice([0, 1, 2]))
    c["width"] = round(rnd.uniform(1.5, 14), rnd.choice([0, 1, 2]))
    c["lineWidth"] = round(rnd.uniform(0.25, 0.9), rnd.choice([2, 3]))
    c["layerHeight"] = round(rnd.uniform(0.08, 0.5), 2)
    c["firstLayerZ"] = round(rnd.uniform(0.05, 0.5), 2)
    c["infill"] = rnd.choice([1.0, 0.9, 0.8, 0.75, 0.7, 0.6, 0.5, round(rnd.uniform(0.4, 1.0), 2)])
    c["stagger"] = rnd.random() < 0.7
    c["layers"] = [[rnd.choice("AABBC"), rnd.choice([0, 90])] for _ in range(rnd.randint(1, 8))]
    for m in "ABC":
        c["materials"][m] = dict(tool=rnd.randint(0, 2), speed=rnd.choice([round(rnd.uniform(1, 15), 1), rnd.randint(2, 12)]),
                                 leadIn=rnd.choice([0.0, 10.0, 40.0, round(rnd.uniform(5, 140), 1)]))
    c["leadInOffset"], c["leadInPitch"] = round(rnd.uniform(0, 6), 2), round(rnd.uniform(0.6, 3), 2)
    c["leadOut"], c["wipe"] = round(rnd.uniform(0, 6), 1), round(rnd.uniform(0, 8), 1)
    c["center"] = [rnd.choice([0.0, round(rnd.uniform(-40, 40), rnd.choice([1, 2, 3, 4]))]) for _ in range(2)]
    c["travelSpeed"], c["zSafe"] = round(rnd.uniform(5, 40), 1), round(rnd.uniform(3, 20), 1)
    c["comments"] = rnd.random() < 0.7
    if rnd.random() < 0.35:
        c["shape"] = "disc"
        c["diameter"] = round(rnd.uniform(3, 30), rnd.choice([0, 1, 2]))
    if rnd.random() < 0.35:
        c["pattern"] = "gyroid"
        c["infill"] = rnd.choice([1.0, 0.7, 0.5, round(rnd.uniform(0.25, 1.0), 2)])
        c["layers"] = c["layers"][:6]
    if rnd.random() < 0.3:
        c["copiesX"], c["copiesY"] = rnd.randint(1, 3), rnd.randint(1, 3)
        c["copyGap"] = rnd.choice([0.0, 3.0, round(rnd.uniform(0, 10), 2)])
    if rnd.random() < 0.25:
        c["mode"] = "speed_ladder"
        c["ladderSpeeds"] = [rnd.choice([rnd.randint(1, 20), round(rnd.uniform(1, 20), 1) + 0.05]) for _ in range(rnd.randint(1, 10))]
        c["ladderMaterial"] = rnd.choice("ABC")
        c["ladderLineLength"], c["ladderPitch"] = round(rnd.uniform(5, 50), 1), round(rnd.uniform(0.8, 5), 2)
    return c


def main():
    rnd = random.Random(1)
    names = list(NAMED) + [f"random #{i}" for i in range(300)]
    cfgs = list(NAMED.values()) + [random_settings(rnd) for _ in range(300)]
    with tempfile.TemporaryDirectory() as tmp:
        cfg_path, out_path = Path(tmp) / "settings.json", Path(tmp) / "out.json"
        cfg_path.write_text(json.dumps(cfgs))
        subprocess.run(["node", str(ROOT / "tests" / "run_page_generator.mjs"), str(ROOT / "index.html"), str(cfg_path), str(out_path)], check=True)
        page = json.loads(out_path.read_text())

    same = different = skipped = 0
    for name, c, j in zip(names, cfgs, page):
        if "invalid" in j:
            skipped += 1
            if not name.startswith("random"):
                print(f"page refused '{name}': {j['invalid'][0]}")
            continue
        if "error" in j:
            different += 1
            print(f"page error on '{name}': {j['error']}")
            continue
        py = python_gcode(c)
        if py == j["gcode"]:
            same += 1
            continue
        different += 1
        a, b = py.splitlines(), j["gcode"].splitlines()
        k = next((i for i, (x, y) in enumerate(zip(a, b)) if x != y), min(len(a), len(b)))
        print(f"'{name}' differs at line {k + 1}: python {a[k] if k < len(a) else None!r}, page {b[k] if k < len(b) else None!r}")
    print(f"identical: {same}, different: {different}, refused by the page's checks: {skipped}")
    sys.exit(1 if different else 0)


if __name__ == "__main__":
    main()
