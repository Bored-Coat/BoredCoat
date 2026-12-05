"""
Bilayer 4D hydrogel strip for the CELLINK BIO X (pneumatic printheads), designed with FullControl.

Idea: every material is printed as ONE uninterrupted extrusion.
  lead-in line(s) on the bed  ->  layer  ->  (Z step while still extruding)  ->  next layer  ->  lead-out tail
so the start-up and shut-down transients of the thixotropic ink land outside the sample and the
only valve interruption inside a 2-material sample is the tool change itself.

MODE = "sample"        the bilayer sample: a rectangular strip or a cylinder (round disc), one or more copies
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
SHAPE = "rect"                  # "rect" = strip LENGTH x WIDTH, "disc" = cylinder (round disc) of DIAMETER
LENGTH = 30.0                   # along X
WIDTH = 5.0                     # along Y
DIAMETER = 20.0                 # disc only
LAYER_HEIGHT = 0.20
FIRST_LAYER_Z = 0.20            # nozzle height for layer 1 (raise/lower if layer 1 is squashed/not sticking)
LINE_WIDTH = 0.50               # width of one printed line (what you tune flow/speed for)
INFILL = 1.00                   # 1.00 = dense (lines touch), 0.70 = 70 % (gaps between lines)
LINE_SPACING = LINE_WIDTH / INFILL   # centre-to-centre distance of neighbouring lines
PATTERN = "lines"               # "lines" = straight lines in the directions of LAYERS, "gyroid" = gyroid
                                # (period 2 x LINE_SPACING; the directions in LAYERS are then not used)
STAGGER = True                  # lines only: shift every other layer by half a line (brick stacking)

# copies: identical samples side by side, COPY_GAP clear of each other (lead-ins and tails included).
# Each material is printed in every copy before the printhead switches.
COPIES_X = 1
COPIES_Y = 1
COPY_GAP = 3.0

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
CENTER = (0.0, 0.0)             # centre of the sample (of all copies together)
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


def line_count(across, staggered=False):
    return int(round((across - W) / LINE_SPACING)) + 1 - (1 if staggered else 0)


def disc_r():
    """Radius of the outermost line centres of the disc."""
    return DIAMETER / 2 - W / 2


def serpentine(angle, staggered):
    """Back-and-forth path filling the footprint (LENGTH x WIDTH strip, or a disc), centred on (0, 0).
    Returns the 4 mirror variants (one starting at each corner)."""
    if angle not in (0, 90):
        raise ValueError("line direction must be 0 or 90")
    disc = SHAPE == "disc"
    if disc:
        along = across = DIAMETER
    else:
        along, across = (LENGTH, WIDTH) if angle == 0 else (WIDTH, LENGTH)
    half = along / 2 - W / 2
    n = line_count(across, staggered)
    b0 = -(n - 1) * LINE_SPACING / 2
    pts = []
    if disc:
        # each line reaches the circle; lines shorter than one line width are left out
        r, k = disc_r(), 0
        for i in range(n):
            b = b0 + i * LINE_SPACING
            h = math.sqrt(max(0.0, r * r - b * b))
            if 2 * h < W:
                continue
            a1, a2 = (-h, h) if k % 2 == 0 else (h, -h)
            pts += [(a1, b), (a2, b)]
            k += 1
    else:
        for i in range(n):
            b = b0 + i * LINE_SPACING
            a1, a2 = (-half, half) if i % 2 == 0 else (half, -half)
            pts += [(a1, b), (a2, b)]
    if angle == 90:
        pts = [(b, a) for a, b in pts]
    return [[(sx * x, sy * y) for x, y in pts] for sx in (1, -1) for sy in (1, -1)]


def gyroid_step():
    return max(LINE_SPACING / 6, 0.1)


def gyroid_curves(i):
    """Gyroid: the lines where sin x cos y + sin y cos z + sin z cos x = 0 at the height of layer i, with
    a period of two line spacings, so neighbouring lines are one line spacing apart on average. Each line
    runs along X or along Y, whichever the gyroid gives at that height. The outermost line is held inside
    the footprint where its wave would leave it. Returns (lines, along_x)."""
    S, PI, disc = LINE_SPACING, math.pi, SHAPE == "disc"
    kz = i * LAYER_HEIGHT * PI / S
    cz, sz = math.cos(kz), math.sin(kz)
    along_x = abs(cz) >= abs(sz)
    nx = line_count(DIAMETER if disc else LENGTH)
    ny = line_count(DIAMETER if disc else WIDTH)
    off_x = S / 2 if nx % 2 == 1 else 0           # centres the lines in the footprint
    off_y = S / 2 if ny % 2 == 0 else 0
    n = ny if along_x else nx
    off_u, off_v = (off_x, off_y) if along_x else (off_y, off_x)
    r = disc_r()
    hu = r if disc else (LENGTH if along_x else WIDTH) / 2 - W / 2
    hv = r if disc else (WIDTH if along_x else LENGTH) / 2 - W / 2
    shift = n // 2 if along_x else (n + 1) // 2
    b0 = -(n - 1) * S / 2
    step = gyroid_step()
    curves = []
    for j in range(n):
        b = b0 + j * S
        ue = math.sqrt(max(0, r * r - b * b)) if disc else hu
        if disc and 2 * ue < W:
            continue
        q = j - shift
        q_odd = q % 2 == 1
        s = (1 if q_odd else -1) if along_x else (-1 if q_odd else 1)
        m = q // 2 if along_x or not q_odd else q // 2 + 1
        N = max(1, math.ceil(2 * ue / step))
        pts = []
        for t in range(N + 1):
            u = -ue + 2 * ue * t / N
            ku = (u - off_u) * PI / S
            if along_x:
                a, bb, c = math.sin(ku), cz, -sz * math.cos(ku)
                if bb < 0:
                    a, bb, c = -a, -bb, -c
            else:
                a, bb, c = sz, math.cos(ku), -cz * math.sin(ku)
                if a < 0:
                    a, bb, c = -a, -bb, -c
            R = math.sqrt(a * a + bb * bb)
            kv = math.atan2(bb, a) + s * math.acos(max(-1, min(1, c / R))) + 2 * PI * m
            lim = math.sqrt(max(0, r * r - u * u)) if disc else hv
            v = max(-lim, min(lim, off_v + kv * S / PI))
            pts.append((u, v) if along_x else (v, u))
        curves.append(pts)
    return curves, along_x


def gyroid_variants(i):
    """The gyroid lines of layer i joined back and forth into one path. Returns 4 variants: starting at
    either outermost line, in either direction."""
    curves, _ = gyroid_curves(i)

    def join(order, fwd0):
        pts = []
        for k, cv in enumerate(order):
            pts += cv if (k % 2 == 0) == fwd0 else cv[::-1]
        return pts

    rev = curves[::-1]
    return [join(curves, True), join(curves, False), join(rev, True), join(rev, False)]


def layer_variants(i, angle):
    return gyroid_variants(i) if PATTERN == "gyroid" else serpentine(angle, STAGGER and i % 2 == 1)


def rim_arc(a, b):
    """Points strictly between a and b along the rim of a disc (5° steps), for the move to the next layer."""
    PI = math.pi
    t0 = math.atan2(a[1], a[0])
    d = math.atan2(b[1], b[0]) - t0
    if d > PI:
        d -= 2 * PI
    elif d < -PI:
        d += 2 * PI
    n = math.ceil(abs(d) / (PI / 36))
    r0, r1 = math.sqrt(a[0] * a[0] + a[1] * a[1]), math.sqrt(b[0] * b[0] + b[1] * b[1])
    out = []
    for k in range(1, n):
        f = k / n
        t, rr = t0 + d * f, r0 + (r1 - r0) * f
        out.append((rr * math.cos(t), rr * math.sin(t)))
    return out


def nearest_variant(variants, xy):
    return min(variants, key=lambda v: math.dist(v[0], xy))


def lead_in_path(end_x, y0, side, length, H):
    """Lead-in on the bed: passes parallel to X between -H and H, the last one at y = y0 ending at
    (end_x, y0), earlier passes stacked further out (`side` = +1/-1 in Y). Returns points in print order."""
    span = 2 * H
    n_pass = max(1, math.ceil(length / span))
    pts, x = [(end_x, y0)], -H
    for k in range(n_pass):
        x = -x
        pts.append((x, y0 + side * k * LEAD_IN_PITCH))
        if k < n_pass - 1:
            pts.append((x, y0 + side * (k + 1) * LEAD_IN_PITCH))
    return pts[::-1]


def P(xy, z=None, ctr=None):
    """Point on the printer; ctr = where (0, 0) of the path goes (the centre, or the centre of one copy)."""
    ctr = CENTER if ctr is None else ctr
    return fc.Point(x=round(ctr[0] + xy[0], 4), y=round(ctr[1] + xy[1], 4), z=z)


def start_run(steps, mat, first_xy, z, ctr=None, tool_change=True, note=None):
    """Travel to the start of an extrusion run; the printhead switch only where the material changes."""
    m = MATERIALS[mat]
    steps.append(fc.Extruder(on=False))
    if tool_change:
        steps.append(fc.ManualGcode(text=f"T{m['tool']} ; material {mat}"))
        steps.append(fc.Printer(print_speed=m["speed"] * 60, travel_speed=TRAVEL_SPEED * 60))
    if note:
        steps.append(fc.ManualGcode(text=note))
    steps.append(P(first_xy, Z_SAFE, ctr))
    steps.append(fc.Point(z=z))
    steps.append(fc.Extruder(on=True))


def tail_of(last, prev):
    """Lead-out tail in the direction of the last move: tail end (valve open) and wipe end (valve closed)."""
    d = math.dist(last, prev)
    ux, uy = (last[0] - prev[0]) / d, (last[1] - prev[1]) / d
    return ((last[0] + ux * LEAD_OUT, last[1] + uy * LEAD_OUT),
            (last[0] + ux * (LEAD_OUT + WIPE), last[1] + uy * (LEAD_OUT + WIPE)))


def end_run(steps, tail, wipe, ctr=None):
    """Tail, valve off, wipe, lift."""
    steps.append(P(tail, None, ctr))
    steps.append(fc.Extruder(on=False))
    steps.append(P(wipe, None, ctr))
    steps.append(fc.Point(z=Z_SAFE))


def layer_z(i):
    return round(FIRST_LAYER_Z + i * LAYER_HEIGHT, 4)


def plan_runs():
    """The path of every run (block of consecutive layers of one material, printed as one continuous
    extrusion) for one sample centred on (0, 0)."""
    runs = []
    for i, (mat, angle) in enumerate(LAYERS):
        if runs and runs[-1][0] == mat:
            runs[-1][1].append((i, angle))
        else:
            runs.append((mat, [(i, angle)]))

    disc = SHAPE == "disc"
    e0 = DIAMETER / 2 if disc else WIDTH / 2
    edge = {-1: e0, 1: e0}                      # outermost |y| already used on each side of the sample
    plan = []
    for r, (mat, layers) in enumerate(runs):
        side = -1 if r % 2 == 0 else 1          # alternate lead-in side so strands never cross
        i0, angle0 = layers[0]
        first = next((v for v in layer_variants(i0, angle0) if v[0][1] * side > 0 and v[0][0] < 0), None)
        if first is None:
            raise ValueError("sample too small: it needs at least 2 lines across in every layer direction")
        y_lead = side * (edge[side] + LEAD_IN_OFFSET)
        lead = lead_in_path(first[0][0], y_lead, side, MATERIALS[mat]["lead_in"], disc_r() if disc else abs(first[0][0]))
        edge[side] = abs(lead[0][1])            # next lead-in on this side goes further out
        here, parts = lead[-1], []
        for i, angle in layers:
            path = first if i == i0 else nearest_variant(layer_variants(i, angle), here)
            parts.append((i, rim_arc(here, path[0]) if disc and i != i0 else [], path))
            here, prev = path[-1], path[-2]
        tail, wipe = tail_of(here, (0.0, 0.0) if disc else prev)   # on a disc the tail leaves straight outward
        plan.append(dict(mat=mat, lead=lead, parts=parts, tail=tail, wipe=wipe))
    return plan


def copy_offsets(plan):
    """Centres of the copies relative to CENTER, in print order: rows from -Y to +Y, back and forth in X.
    Neighbours are spaced so that everything one copy prints, lead-ins, tails and wipes included, stays
    COPY_GAP clear of the next."""
    nx, ny = COPIES_X, COPIES_Y
    if nx * ny == 1:
        return [(0, 0)]
    pts = []
    for run in plan:
        pts += run["lead"]
        for _, conn, path in run["parts"]:
            pts += conn + path
        pts += [run["tail"], run["wipe"]]
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    px = max(xs) - min(xs) + W + COPY_GAP
    py = max(ys) - min(ys) + W + COPY_GAP
    out = []
    for j in range(ny):
        for k in range(nx):
            c = k if j % 2 == 0 else nx - 1 - k
            out.append(((c - (nx - 1) / 2) * px, (j - (ny - 1) / 2) * py))
    return out


def build_sample():
    """Each run is printed in every copy before the next run, so the printhead switches only between runs."""
    plan = plan_runs()
    offsets = copy_offsets(plan)
    steps = []
    for run in plan:
        for c, (ox, oy) in enumerate(offsets):
            ctr = (CENTER[0] + ox, CENTER[1] + oy)
            note = f"; copy {c + 1} of {len(offsets)}" if len(offsets) > 1 else None
            start_run(steps, run["mat"], run["lead"][0], FIRST_LAYER_Z, ctr, c == 0, note)
            steps += [P(xy, None, ctr) for xy in run["lead"][1:]]
            for i, conn, path in run["parts"]:
                # Z step happens on the way, valve open; on a disc the way follows the rim
                steps += [P(xy, layer_z(i) if k == 0 else None, ctr) for k, xy in enumerate(conn + path[:1])]
                steps += [P(xy, None, ctr) for xy in path[1:]]
            end_run(steps, run["tail"], run["wipe"], ctr)
    return steps


def build_speed_ladder():
    mat = LADDER_MATERIAL
    half = LADDER_LINE_LENGTH / 2
    n = len(LADDER_SPEEDS)
    y_first = -(n - 1) * LADDER_PITCH / 2
    lead = lead_in_path(-half, y_first - LADDER_PITCH, -1, MATERIALS[mat]["lead_in"], half)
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
    end_run(steps, *tail_of((x, y), prev))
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
    print(f"valve openings (extrusion starts): {openings}" + (f" for {COPIES_X * COPIES_Y} copies" if COPIES_X * COPIES_Y > 1 else ""))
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
        size = DIAMETER if SHAPE == "disc" else LENGTH
        print(f"Timoshenko estimate: radius {1 / k:.1f} mm, bend angle {math.degrees(k * size):.0f} deg over {size} mm; "
              f"best thickness ratio bottom:top for this modulus ratio = {E_RATIO ** -0.5:.2f}")
    path = Path(__file__).with_name(NAME + ("" if MODE == "sample" else "_speed_ladder") + ".gcode")
    path.write_text(to_biox_gcode(steps))
    print("saved", path)
    if SHOW_PREVIEW:
        fc.transform(steps, "plot", fc.PlotControls(style="line", color_type="print_sequence"))
