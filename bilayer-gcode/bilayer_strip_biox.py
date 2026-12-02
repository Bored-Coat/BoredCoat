"""
Bilayer 4D hydrogel strip for the CELLINK BIO X (pneumatic printheads), designed with FullControl.

Idea: every material is printed as ONE uninterrupted extrusion.
  lead-in line(s) on the bed  ->  layer  ->  (Z step while still extruding)  ->  next layer  ->  lead-out tail
so the start-up and shut-down transients of the thixotropic ink land outside the sample and the
only valve interruption inside a 2-material sample is the tool change itself.

MODE = "sample"        the bilayer strip
MODE = "speed_ladder"  one material, lines printed at different speeds at a fixed pressure,
                       to find the speed that gives the target line width (tune speed, not pressure)

Coordinates: X0 Y0 = centre of the print surface, Z0 = nozzle touching the surface (BIO X calibration).
Strip long axis = X.  All lengths in mm, speeds in mm/s.

index.html in the same repository is the browser version of this script and writes identical G-code.
If you change the toolpath logic here, change it there too.
"""
import math
from pathlib import Path

import fullcontrol as fc

# ----------------------------------------------------------------------------------------------
# PARAMETERS
# ----------------------------------------------------------------------------------------------
MODE = "sample"                 # "sample" or "speed_ladder"
NAME = "bilayer_30x5_2to2"      # output file name (without .gcode)
SHOW_PREVIEW = True             # FullControl plot (opens in the browser)

# sample geometry
LENGTH = 30.0                   # along X
WIDTH = 5.0                     # along Y
LAYER_HEIGHT = 0.20
FIRST_LAYER_Z = 0.20            # nozzle height for layer 1 (raise/lower if layer 1 is squashed/not sticking)
LINE_WIDTH = 0.50               # width of one printed line (what you tune flow/speed for)
INFILL = 1.00                   # 1.00 = dense (lines touch), 0.70 = 70 % (gaps between lines)
LINE_SPACING = LINE_WIDTH / INFILL   # centre-to-centre distance of neighbouring lines
STAGGER = True                  # shift every other layer by half a line (brick stacking, no through-seams)

# materials: BIO X printhead index (0, 1, 2 = printhead 1, 2, 3), print speed, length of lead-in line
MATERIALS = {
    "A": dict(tool=0, speed=6.0, lead_in=40.0),
    "B": dict(tool=1, speed=6.0, lead_in=40.0),
}

# layer stack, bottom -> top: (material, line direction in degrees: 0 = along the strip, 90 = across it)
LAYERS = [("A", 0), ("A", 90), ("B", 90), ("B", 0)]

# bilayer estimate printed to the console (replace with your measured values)
E_RATIO = 1.0                   # swollen modulus of the bottom material / top material
MISMATCH_STRAIN = 0.10          # difference in free linear swelling strain between the two materials

# lead-in / lead-out
LEAD_IN_OFFSET = 4.0            # gap between the sample edge and the nearest lead-in line (> LEAD_OUT, so a
                                # tail leaving a 90° layer sideways stops short of the lead-in)
LEAD_IN_PITCH = 1.5             # distance between lead-in passes
LEAD_OUT = 3.0                  # tail printed past the end of the last line (valve still open)
WIPE = 5.0                      # further move with the valve closed before lifting

# machine
CENTER = (0.0, 0.0)
TRAVEL_SPEED = 20.0
Z_SAFE = 10.0                   # travel / tool-change height
START_GCODE = "G21 ; mm\nG90 ; absolute coordinates\nM83 ; relative E (on pneumatic heads E only opens the valve)"
END_GCODE = ""                  # e.g. "M84"
COMMENTS = True                 # set False if your firmware version dislikes ';' comments

# speed ladder
LADDER_MATERIAL = "A"
LADDER_SPEEDS = [3, 4, 5, 6, 8, 10, 12]   # one line per speed
LADDER_LINE_LENGTH = 30.0
LADDER_PITCH = 2.5

# ----------------------------------------------------------------------------------------------
# GEOMETRY
# ----------------------------------------------------------------------------------------------
W = LINE_WIDTH


def serpentine(angle, staggered):
    """Back-and-forth path filling the LENGTH x WIDTH footprint, centred on (0, 0).
    Returns the 4 mirror variants (one starting at each corner)."""
    if angle not in (0, 90):
        raise ValueError("line direction must be 0 or 90")
    along, across = (LENGTH, WIDTH) if angle == 0 else (WIDTH, LENGTH)
    half = along / 2 - W / 2
    n = int(round((across - W) / LINE_SPACING)) + 1 - (1 if staggered else 0)
    b0 = -(n - 1) * LINE_SPACING / 2
    pts = []
    for i in range(n):
        b = b0 + i * LINE_SPACING
        a1, a2 = (-half, half) if i % 2 == 0 else (half, -half)
        pts += [(a1, b), (a2, b)]
    if angle == 90:
        pts = [(b, a) for a, b in pts]
    return [[(sx * x, sy * y) for x, y in pts] for sx in (1, -1) for sy in (1, -1)]


def nearest_variant(variants, xy):
    return min(variants, key=lambda v: math.dist(v[0], xy))


def lead_in_path(end_x, y0, side, length):
    """Lead-in on the bed: passes parallel to X, the last one at y = y0 ending at (end_x, y0),
    earlier passes stacked further out (`side` = +1/-1 in Y). Returns points in print order."""
    span = 2 * abs(end_x)
    n_pass = max(1, math.ceil(length / span))
    pts, x = [(end_x, y0)], end_x
    for k in range(n_pass):
        x = -x
        pts.append((x, y0 + side * k * LEAD_IN_PITCH))
        if k < n_pass - 1:
            pts.append((x, y0 + side * (k + 1) * LEAD_IN_PITCH))
    return pts[::-1]


def P(xy, z=None):
    return fc.Point(x=round(CENTER[0] + xy[0], 4), y=round(CENTER[1] + xy[1], 4), z=z)


def start_run(steps, mat, first_xy, z):
    """Tool change + travel to the start of an extrusion run."""
    m = MATERIALS[mat]
    steps.append(fc.Extruder(on=False))
    steps.append(fc.ManualGcode(text=f"T{m['tool']} ; material {mat}"))
    steps.append(fc.Printer(print_speed=m["speed"] * 60, travel_speed=TRAVEL_SPEED * 60))
    steps.append(P(first_xy, Z_SAFE))
    steps.append(fc.Point(z=z))
    steps.append(fc.Extruder(on=True))


def end_run(steps, last, prev, z):
    """Lead-out tail in the direction of the last move, valve off, wipe, lift."""
    d = math.dist(last, prev)
    ux, uy = (last[0] - prev[0]) / d, (last[1] - prev[1]) / d
    steps.append(P((last[0] + ux * LEAD_OUT, last[1] + uy * LEAD_OUT)))
    steps.append(fc.Extruder(on=False))
    steps.append(P((last[0] + ux * (LEAD_OUT + WIPE), last[1] + uy * (LEAD_OUT + WIPE))))
    steps.append(fc.Point(z=Z_SAFE))


def layer_z(i):
    return round(FIRST_LAYER_Z + i * LAYER_HEIGHT, 4)


def build_sample():
    # group consecutive layers of the same material into runs (one continuous extrusion each)
    runs = []
    for i, (mat, angle) in enumerate(LAYERS):
        if runs and runs[-1][0] == mat:
            runs[-1][1].append((i, angle))
        else:
            runs.append((mat, [(i, angle)]))

    steps = []
    edge = {-1: WIDTH / 2, 1: WIDTH / 2}        # outermost |y| already used on each side of the strip
    for r, (mat, layers) in enumerate(runs):
        side = -1 if r % 2 == 0 else 1          # alternate lead-in side so strands never cross
        i0, angle0 = layers[0]
        variants = serpentine(angle0, STAGGER and i0 % 2 == 1)
        first = next((v for v in variants if v[0][1] * side > 0 and v[0][0] < 0), None)
        if first is None:
            raise ValueError("strip too small: it needs at least 2 lines across in every layer direction")
        y_lead = side * (edge[side] + LEAD_IN_OFFSET)
        lead = lead_in_path(first[0][0], y_lead, side, MATERIALS[mat]["lead_in"])
        edge[side] = abs(lead[0][1])            # next lead-in on this side goes further out

        start_run(steps, mat, lead[0], FIRST_LAYER_Z)
        steps += [P(xy) for xy in lead[1:]]
        here = lead[-1]
        for i, angle in layers:
            path = first if i == i0 else nearest_variant(serpentine(angle, STAGGER and i % 2 == 1), here)
            steps.append(P(path[0], layer_z(i)))             # Z step happens on the way, valve open
            steps += [P(xy) for xy in path[1:]]
            here, prev = path[-1], path[-2]
        end_run(steps, here, prev, layer_z(layers[-1][0]))
    return steps


def build_speed_ladder():
    mat = LADDER_MATERIAL
    half = LADDER_LINE_LENGTH / 2
    n = len(LADDER_SPEEDS)
    y_first = -(n - 1) * LADDER_PITCH / 2
    lead = lead_in_path(-half, y_first - LADDER_PITCH, -1, MATERIALS[mat]["lead_in"])
    steps = []
    start_run(steps, mat, lead[0], FIRST_LAYER_Z)
    steps += [P(xy) for xy in lead[1:]]
    x = -half
    for k, v in enumerate(LADDER_SPEEDS):
        y = y_first + k * LADDER_PITCH
        steps.append(P((x, y)))
        steps.append(fc.Printer(print_speed=v * 60))
        steps.append(fc.ManualGcode(text=f"; line {k + 1}: {v} mm/s"))
        prev, x = (x, y), -x
        steps.append(P((x, y)))
    end_run(steps, (x, y), prev, FIRST_LAYER_Z)
    return steps


# ----------------------------------------------------------------------------------------------
# BIO X G-CODE  (G1 with an E word = valve open, G1 without E = travel; format of CELLINK's own examples)
# ----------------------------------------------------------------------------------------------
def to_biox_gcode(steps):
    out = [START_GCODE]
    pos = {"x": None, "y": None, "z": None}
    last = dict(pos)
    valve, f_print, f_travel = False, 300.0, 1200.0
    for s in steps:
        if isinstance(s, fc.Extruder):
            if s.on is not None:
                valve = s.on
        elif isinstance(s, fc.Printer):
            f_print = s.print_speed if s.print_speed is not None else f_print
            f_travel = s.travel_speed if s.travel_speed is not None else f_travel
        elif isinstance(s, fc.ManualGcode):
            out.append(s.text)
            if s.text.startswith("T"):          # after a tool change write X, Y and Z again in full
                last, pos = dict(pos), {"x": None, "y": None, "z": None}
        elif isinstance(s, fc.Point):
            words = []
            for ax in "xyz":
                v = getattr(s, ax)
                if v is None and pos[ax] is None and last[ax] is not None:
                    v = last[ax]
                if v is not None and (pos[ax] is None or abs(v - pos[ax]) > 1e-6):
                    words.append(f"{ax.upper()}{v + 0.0:.3f}".replace("-0.000", "0.000"))
                    pos[ax] = v
            if words:
                out.append("G1 " + " ".join(words) + (" E1" if valve else "") + f" F{(f_print if valve else f_travel):.0f}")
    if END_GCODE:
        out.append(END_GCODE)
    text = "\n".join(out) + "\n"
    if not COMMENTS:
        text = "\n".join(l.split(";")[0].rstrip() for l in text.splitlines() if l.split(";")[0].strip()) + "\n"
    return text


def report(steps):
    """Printed length, time and volume per material + number of valve openings."""
    pos, valve, mat, speed = [None, None, None], False, None, 1.0
    stats, openings = {}, 0
    for s in steps:
        if isinstance(s, fc.Extruder) and s.on is not None:
            openings += int(s.on and not valve)
            valve = s.on
        elif isinstance(s, fc.Printer) and s.print_speed is not None:
            speed = s.print_speed / 60
        elif isinstance(s, fc.ManualGcode) and s.text.startswith("T"):
            mat = s.text.split("material ")[-1]
        elif isinstance(s, fc.Point):
            new = [v if v is not None else p for v, p in zip((s.x, s.y, s.z), pos)]
            if valve and None not in pos:
                d = math.dist(new, pos)
                st = stats.setdefault(mat, [0.0, 0.0])
                st[0] += d
                st[1] += d / speed
            pos = new
    print(f"valve openings (extrusion starts): {openings}")
    for m, (length, t) in stats.items():
        vol = length * W * LAYER_HEIGHT
        q = W * LAYER_HEIGHT * MATERIALS[m]["speed"]
        print(f"material {m}: {length:6.0f} mm printed incl. lead-in, {t:5.0f} s, ~{vol:5.1f} uL at {W} x {LAYER_HEIGHT} mm line; "
              f"flow needed {q:.2f} uL/s = {q * 60:.0f} uL/min (gel ~1 mg/uL)")


def timoshenko(h1, h2, e1_over_e2, mismatch_strain):
    """Curvature (1/mm) of a two-layer strip, Timoshenko 1925. Small-strain estimate."""
    m, n = h1 / h2, e1_over_e2
    return 6 * mismatch_strain * (1 + m) ** 2 / ((h1 + h2) * (3 * (1 + m) ** 2 + (1 + m * n) * (m * m + 1 / (m * n))))


if __name__ == "__main__":
    steps = build_sample() if MODE == "sample" else build_speed_ladder()
    report(steps)
    mats = [m for m, _ in LAYERS]
    if MODE == "sample" and len(set(mats)) == 2 and mats == sorted(mats, key=mats.index):
        h1 = mats.count(mats[0]) * LAYER_HEIGHT
        h2 = mats.count(mats[-1]) * LAYER_HEIGHT
        k = timoshenko(h1, h2, E_RATIO, MISMATCH_STRAIN)
        print(f"Timoshenko estimate: radius {1 / k:.1f} mm, bend angle {math.degrees(k * LENGTH):.0f} deg over {LENGTH} mm; "
              f"best thickness ratio bottom:top for this modulus ratio = {E_RATIO ** -0.5:.2f}")
    path = Path(__file__).with_name(NAME + ("" if MODE == "sample" else "_speed_ladder") + ".gcode")
    path.write_text(to_biox_gcode(steps))
    print("saved", path)
    if SHOW_PREVIEW:
        fc.transform(steps, "plot", fc.PlotControls(style="line", color_type="print_sequence"))
