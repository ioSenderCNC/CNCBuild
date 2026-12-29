#!/usr/bin/env python3
"""The spring-loaded sensor mounts, X end plate and X carriage: STL, checks, sheet.

    python -m pip install manifold3d numpy
    python tools/make-sensor-mount.py

Writes linear-encoder/sensor-mount/sensor-mount-{end-plate,x-carriage}.stl and .html.

A printed leaf lies on the plate's near face - the end plate's INBOARD face, the
carriage plate's FRONT face - under the middle two doubler bolts. A tube on its
free end reaches through the o35 hole and carries the sensor board. The tube is
PRELOAD too long, so the strip pushes it back and the leaf bends: that bend is
the spring.

THE CARRIAGE LEAF IS THINNER BECAUSE THE Z BALL NUT PASSES OVER IT. The nut's
housing clears the plate by NUT_GAP and its travel covers both the bolts and the
hole, so the bolt heads and the bent end of the leaf both have to pass under it.

NOT part of regen.ps1: this is the one generator that needs third-party
packages, and the rest of the chain is stdlib only.

FRAME - the way it prints. x across the plate (its centreline is x 0), y from the
two bolts toward the hole, z from the bed: z 0 is the leaf's near face, z T_LEAF
is the face that lies on the plate, and the tube goes on up toward the beam. On
the end plate y runs UP the machine; on the carriage it runs DOWN.
"""
from __future__ import annotations

import math
import struct
import sys
from pathlib import Path

import numpy as np
from manifold3d import CrossSection, Manifold

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dims import _load                                           # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "linear-encoder" / "sensor-mount"

reg = _load()


R = reg.value


# ---- from the registry
HEAD_D, HEAD_H = R("FLANGE_M5_D"), R("FLANGE_M5_H")
NUT_GAP = R("NUT_TOP_Z") - 2 * R("NUT_AXIS_TO_FACE")     # nut housing to plate

# ---- his
BOLT_HALF = 15.0            # the middle two doubler bolts are 30 apart
BORE_D = 35.0
BEAM_RAISE = R("X_BEAM_RAISE")

# ---- from sensor-board.md
BOARD_T = 1.6
BOARD_HOLE_R = 15.5         # two o3.2 holes, above and below the chip
TUBE_ID = 27.0              # every part on the board is inside this
STANDOFF = 3.2              # board face to strip face, set by the runners:
                            # 1.2 chip + 1 gap + 1.0 of tape standing out of its dado

# ---- chosen here
TUBE_OD = 34.0
PRELOAD = 2.0               # how far the strip pushes the tube back
TIP_PAST_BORE = 16.5        # on the end plate, stops short of the X rail
WASHER_HOLE = 10.4          # M5 washers, o10 x 1, stacked to the leaf's thickness
SPIGOT_D, SPIGOT_H = 3.0, 1.4
PILOT_D, PILOT_DEEP = 1.6, 10.0     # M2 x 10 cuts its own thread
E_PETG = 2000.0             # MPa, a typical figure and not a measurement
CABLE_W, CABLE_H = 12.0, 4.0        # the way out below the hole, carriage only

VARIANTS = {
    "end-plate": dict(
        T_PLATE=R("T_X_ENDPLATE"), DEPTH=R("SENSOR_DEPTH_XEP"),
        B=R("BEAM_SEAM_XEP") - R("DOUBLER_BOLT_X_PLATE"),
        T_LEAF=3.0, ROOT_W=46.0, NECK_W=24.0,
        HEAD_HALF_W=16.0,   # flats either side of the hole, clear of the shelf bar
        UP=True),
    "x-carriage": dict(
        T_PLATE=R("T_X_CARRIAGE_PLATE"), DEPTH=R("SENSOR_DEPTH_XC"),
        B=R("X_DOUBLER_BOLT_XC") - 91.0,        # Sheet 3a's S1 is at 91
        T_LEAF=2.0, ROOT_W=60.0, NECK_W=60.0, HEAD_HALF_W=30.0,
        UP=False),
}


def configure(name):
    """Set the module's working dimensions for one mount."""
    g = globals()
    g.update(VARIANTS[name], NAME=name)
    g["Y_LO"] = -13.5
    g["LEAF_L"] = B + TIP_PAST_BORE - Y_LO
    neck = ([(9.0, ROOT_W / 2), (20.0, NECK_W / 2), (B - 24.0, NECK_W / 2),
             (B - 13.0, HEAD_HALF_W)] if NECK_W < ROOT_W else [])
    g["OUTLINE_HALF"] = [   # half-width against y, along the leaf
        (Y_LO, ROOT_W / 2), *neck, (B + 7.0, HEAD_HALF_W), (B + TIP_PAST_BORE, 9.0)]
    g["FORCE"], g["TILT"], g["STRAIN"] = spring()
    g["TUBE_L"] = DEPTH - STANDOFF - BOARD_T + PRELOAD


def half_w(y):
    ys, ws = zip(*OUTLINE_HALF)
    return float(np.interp(y, ys, ws))


# ---- the spring: a cantilever from the flange head's edge to the tube's edge,
# loaded on the tube's axis. Integrated, because the root is wider than the neck.
def spring():
    y0, y1 = HEAD_D / 2, B - TUBE_OD / 2
    y = np.linspace(y0, y1, 4001)
    ei = np.array([E_PETG * 2 * half_w(v) * T_LEAF ** 3 / 12 for v in y])
    curv = (B - y) / ei                       # per newton
    dy = y[1] - y[0]
    trap = lambda f: float(((f[1:] + f[:-1]) / 2).sum() * dy)
    theta, defl = trap(curv), trap(curv * (B - y))
    force = PRELOAD / defl
    strain = float((curv * force * T_LEAF / 2).max())
    return force, math.degrees(theta * force), strain


def cyl(d, h, x=0.0, y=0.0, z=0.0, seg=128):
    return Manifold.cylinder(h, d / 2, d / 2, seg).translate((x, y, z))


def box(x0, x1, y0, y1, z0, z1):
    return Manifold.cube((x1 - x0, y1 - y0, z1 - z0)).translate((x0, y0, z0))


def tilted(m, deg):
    """Turn about the tube's root: the bore centre on the leaf's outboard face."""
    return (m.translate((0, -B, -T_LEAF)).rotate((deg, 0, 0))
            .translate((0, B, T_LEAF)))


def build():
    right = [(w, y) for y, w in OUTLINE_HALF]
    pts = right + [(-x, y) for x, y in reversed(right)]
    leaf = Manifold.extrude(CrossSection([pts]), T_LEAF)

    top = T_LEAF + TUBE_L
    tube = cyl(TUBE_OD, TUBE_L + 1.5, 0, B, T_LEAF - 1.5)
    for s in (-1, 1):
        tube += cyl(SPIGOT_D, SPIGOT_H + 0.5, 0, B + s * BOARD_HOLE_R, top - 0.5, 48)
    cut = cyl(TUBE_ID, TUBE_L + 20, 0, B, T_LEAF - 10)
    for s in (-1, 1):
        cut += cyl(PILOT_D, PILOT_DEEP + 5, 0, B + s * BOARD_HOLE_R,
                   top + SPIGOT_H - PILOT_DEEP, 32)

    # rotate(+x) carries +z toward -y, which is DOWN the leaf, toward the bolts.
    # Pressing the tube back tips it the other way and stands it square.
    # The tube is wider than the leaf's flats by 1 a side, so it starts at the
    # leaf's own width, stays there for as much as the strip pushes back beside
    # the shelf bar and 1 more, then flares out at 45 degrees.
    w, z, k = HEAD_HALF_W, T_LEAF, PRELOAD + 1.0
    flare = (Manifold.extrude(CrossSection([[(-w, 0), (w, 0), (w, k), (w + 40, k + 40),
                                             (w + 40, 90), (-w - 40, 90),
                                             (-w - 40, k + 40), (-w, k)]]), 200)
             .rotate((90, 0, 0)).translate((0, 200, z)))
    body = leaf + (tilted(tube, TILT) ^ flare)
    body -= tilted(cut, TILT)
    for s in (-1, 1):
        body -= cyl(WASHER_HOLE, 10, s * BOLT_HALF, 0, -1, 64)
        if UP:
            body -= box(s * 4 - 1.25, s * 4 + 1.25, -2.5, 2.5, -1, 10)
    if UP:
        body -= box(-5, 5, -2.5, 2.5, T_LEAF - 1.4, 10)  # the tie passes behind
    else:
        body -= box(-CABLE_W / 2, CABLE_W / 2, B + 5, B + 40, -1, T_LEAF + CABLE_H)
    return body


def pressed(m):
    """The tube end as it sits on the machine: pushed back and stood square."""
    return tilted(m, -TILT).translate((0, 0, -PRELOAD))


def checks(part):
    ok = True

    def say(good, text):
        nonlocal ok
        ok &= bool(good)
        print(("  ok    " if good else "  FAIL  ") + text)

    say(part.status().name == "NoError" and part.volume() > 0, "solid is closed")
    say(len(part.decompose()) == 1, "one piece")
    bb = part.bounding_box()
    lb = (part ^ box(-60, 60, -60, 200, -1, T_LEAF - 0.01)).bounding_box()
    say(abs((lb[4] - lb[1]) - LEAF_L) < 0.01, f"leaf {lb[4]-lb[1]:.1f} long, {lb[3]-lb[0]:.1f} wide; {bb[5]-bb[2]:.1f} tall overall")
    say(abs(bb[2]) < 1e-6, "sits flat on the bed")

    # what is around it, in the same frame, with the X beam up BEAM_RAISE
    t = T_LEAF
    plate = box(-77, 77, -35, 210, t, t + T_PLATE) - cyl(BORE_D, 40, 0, B, t - 10, 256)
    rail_under = B + BORE_D / 2
    rail = box(-17, 3, rail_under, rail_under + 20, -60, t)
    shelf_top = B + BEAM_RAISE
    shelf = box(-77, -17, shelf_top - 50.8, shelf_top, t - 25.4, t)
    if UP:
        around = {"X rail": rail, "shelf bar": shelf}
        # front block bolts: 20.5 off centre as cut, 22 as drawn, both columns
        for off in (20.5, 22.0):
            heads = Manifold()
            for col in (64.0, 96.0):
                heads += cyl(HEAD_D, HEAD_H, off, col - 35.0, t - HEAD_H, 64)
            around[f"block bolt heads at {off}"] = heads
    else:
        half, r_in = R("NUT_W") / 2, R("Z_RAIL_COL") - R("RAIL_W") / 2
        around = {
            "Z ball nut, along its whole travel": box(-half, half, -130, 170, t - 60, t - NUT_GAP),
            "Z rails": box(-r_in - 20, -r_in, -130, 190, t - 30, t) + box(r_in, r_in + 20, -130, 190, t - 30, t),
            "BF12": box(-30.1, 30.1, 166, 186, t - 43, t)}
    bolts = Manifold()
    for s in (-1, 1):
        bolts += cyl(HEAD_D, HEAD_H, s * BOLT_HALF, 0, -HEAD_H, 64)

    # The leaf bends progressively. The free shape and the tube end's pressed
    # shape are its two extremes, so each neighbour is asked about both.
    tube_end = part ^ box(-40, 40, B - 17.5, 200, -10, 100)
    shapes = {"relaxed": part, "pressed": pressed(tube_end)}
    for state, shape in shapes.items():
        if state == "relaxed":
            # Leaf and plate share a face by design; ask only about the hole.
            hit = (shape ^ box(-40, 40, -40, 200, t + 0.01, 100) ^ plate).volume()
            gap = (shape ^ box(-40, 40, -40, 200, t + 0.05, 100)).min_gap(plate, 5)
        else:
            hit, gap = (shape ^ plate).volume(), shape.min_gap(plate, 5)
        say(hit < 1e-3, f"{state}: tube in the o35 hole, {gap:.2f} clear")
        if state == "relaxed":
            shape = shape + bolts
        for name, solid in around.items():
            hit, gap = (shape ^ solid).volume(), shape.min_gap(solid, 20)
            say(hit < 1e-3 and gap > 0.4, f"{state}: {name}, {gap:.2f} clear")

    # the board's seat, measured off the pressed solid rather than assumed
    strip = t + DEPTH
    v = np.asarray(pressed(part).to_mesh().vert_properties)[:, :3]
    r = np.hypot(v[:, 0], v[:, 1] - B)
    # away from x 0, where the pegs stand above the seat on the same radius
    rim = v[(abs(r - TUBE_OD / 2) < 0.02) & (v[:, 2] > strip - 15) & (abs(v[:, 0]) > 3)]
    seat = rim[:, 2]
    say(np.ptp(seat) < 0.02, f"board seat square to the strip within {np.ptp(seat):.3f}")
    got = strip - seat.mean() - BOARD_T
    say(abs(got - STANDOFF) < 0.02, f"board face to strip {got:.2f}")
    say(STRAIN < 0.005, f"leaf strain {STRAIN*100:.2f} %")
    return ok


def write_stl(part, path):
    m = part.to_mesh()
    v = np.asarray(m.vert_properties)[:, :3].astype("<f4")
    tri = v[np.asarray(m.tri_verts)]
    n = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)
    rec = np.zeros(len(tri), dtype=[("n", "<f4", 3), ("v", "<f4", (3, 3)), ("a", "<u2")])
    rec["n"], rec["v"] = n, tri
    path.write_bytes(f"sensor mount, {NAME}".encode().ljust(80) + struct.pack("<I", len(tri)) + rec.tobytes())
    return len(tri)


# ---- the sheet
def sheet():
    S = 3.0                                            # px per mm
    # drawn the way up it goes on the machine: the hole is above the bolts on the
    # end plate and below them on the carriage
    ox = 190
    oy = 105 + ((B + TIP_PAST_BORE) if UP else -Y_LO) * S
    X = lambda x: ox + x * S
    Y = lambda y: oy + (-y if UP else y) * S
    away = 1 if UP else -1                              # page direction past the root
    o = []

    def line(x0, y0, x1, y1, c="#06c", w=1, dash=""):
        o.append(f'<line x1="{x0:.1f}" y1="{y0:.1f}" x2="{x1:.1f}" y2="{y1:.1f}" stroke="{c}" stroke-width="{w}"' + (f' stroke-dasharray="{dash}"' if dash else "") + '/>')

    def text(x, y, s, c="#06c", a="middle"):
        o.append(f'<text x="{x:.1f}" y="{y:.1f}" fill="{c}" text-anchor="{a}">{s}</text>')

    def circ(x, y, d, c="#111", f="none", dash=""):
        o.append(f'<circle cx="{X(x):.1f}" cy="{Y(y):.1f}" r="{d/2*S:.1f}" stroke="{c}" fill="{f}" stroke-width="1.4"' + (f' stroke-dasharray="{dash}"' if dash else "") + '/>')

    def dim_h(x0, x1, y, s):
        for x in (x0, x1):
            line(x, y - 5, x, y + 5)
        line(x0, y, x1, y)
        text((x0 + x1) / 2, y - 5, s)

    def dim_v(y0, y1, x, s, side=1):
        for y in (y0, y1):
            line(x - 5, y, x + 5, y)
        line(x, y0, x, y1)
        text(x + 8 * side, (y0 + y1) / 2 + 4, s, a="start" if side > 0 else "end")

    # front view: the face that lies on the end plate, tube toward the reader
    pts = [(w, y) for y, w in OUTLINE_HALF]
    pts += [(-x, y) for x, y in reversed(pts)]
    o.append('<polygon points="' + " ".join(f"{X(x):.1f},{Y(y):.1f}" for x, y in pts)
             + '" fill="#e8f0fa" stroke="#111" stroke-width="1.6"/>')
    circ(0, B, TUBE_OD, f="#cfe0f3")
    circ(0, B, TUBE_ID, f="#fff")
    for s in (-1, 1):
        circ(0, B + s * BOARD_HOLE_R, SPIGOT_D, f="#fff")
        circ(s * BOLT_HALF, 0, WASHER_HOLE, f="#fff")
        o.append(f'<rect x="{X(s*4-1.25):.1f}" y="{Y(2.5):.1f}" width="{2.5*S}" height="{5*S}" fill="#fff" stroke="#111"/>') if UP else None
    if not UP:
        o.append(f'<rect x="{X(-CABLE_W/2):.1f}" y="{Y(B+TUBE_ID/2-1):.1f}" width="{CABLE_W*S}" height="{(TIP_PAST_BORE-TUBE_ID/2+2)*S:.1f}" fill="none" stroke="#111" stroke-dasharray="4 3"/>')
    text(X(0), 22, f"Face that lies on the {PLATE}", "#111")
    xl = X(-ROOT_W / 2)
    dim_v(Y(B + TIP_PAST_BORE), Y(Y_LO), xl - 45, f"{LEAF_L:g}", -1)
    dim_v(Y(B), Y(0), xl - 12, f"{B:g}", -1)
    line(X(-15), Y(0), xl - 12, Y(0), dash="3 3")
    line(X(0), Y(B), xl - 12, Y(B), dash="3 3")
    dim_h(X(-ROOT_W / 2), X(ROOT_W / 2), Y(Y_LO) + (26 if UP else -14), f"{ROOT_W:g}")
    dim_h(X(-BOLT_HALF), X(BOLT_HALF), Y(-9.2 if UP else 14), f"{2*BOLT_HALF:g}")
    if NECK_W < ROOT_W:
        dim_h(X(-NECK_W / 2), X(NECK_W / 2), Y(43), f"{NECK_W:g}")
    xr = X(ROOT_W / 2) + 12
    notes = [(B + 12, f"tube &#248;{TUBE_OD:g} outside, &#248;{TUBE_ID:g} inside"),
             (B + 6, f"two pegs &#248;{SPIGOT_D:g}, {2*BOARD_HOLE_R:g} apart, &#248;{PILOT_D:g} hole in each"),
             (3, f"two holes &#248;{WASHER_HOLE:g} for the washers"),
             (-3, "two slots for the cable tie") if UP
             else (B, f"gap {CABLE_W:g} wide for the cable")]
    for y, s in notes:
        text(xr, Y(y) + 4, s, "#111", "start")

    # side view, on the machine: strip to the right, leaf bent back
    z0 = 640
    Z = lambda z: z0 + z * S
    dep = T_LEAF + DEPTH
    text(Z(18), 22, "On the machine, from the side", "#111")
    g = lambda z0_, z1_, y0_, y1_, f, c="#111": o.append(
        f'<rect x="{Z(z0_):.1f}" y="{min(Y(y0_), Y(y1_)):.1f}" width="{(z1_-z0_)*S:.1f}" height="{(y1_-y0_)*S:.1f}" fill="{f}" stroke="{c}"/>')
    g(T_LEAF, T_LEAF + T_PLATE, -20, B - BORE_D / 2, "#ddd", "#777")
    g(T_LEAF, T_LEAF + T_PLATE, B + BORE_D / 2, B + 24, "#ddd", "#777")
    g(T_LEAF + T_PLATE, T_LEAF + 2 * T_PLATE, -20, 20, "#eee", "#777")
    g(dep, dep + R("T_FRONT_STRIP"), B - 22.5, B + 22.5, "#f3e3c4", "#b06000")
    # leaf, sampled off the same cantilever shape
    yy = np.linspace(HEAD_D / 2, B - TUBE_OD / 2, 60)
    ei = np.array([2 * half_w(v) for v in yy])
    k = (B - yy) / ei
    h = yy[1] - yy[0]
    th = np.concatenate([[0], np.cumsum((k[1:] + k[:-1]) / 2) * h])
    de = np.concatenate([[0], np.cumsum((th[1:] + th[:-1]) / 2) * h])
    end = de[-1] + th[-1] * TUBE_OD / 2
    de, slope = de * PRELOAD / end, th[-1] * PRELOAD / end
    prof = [(Y_LO, 0.0), *zip(yy, de), (B + TIP_PAST_BORE, PRELOAD + slope * TIP_PAST_BORE)]
    poly = [(-d, y) for y, d in prof] + [(T_LEAF - d, y) for y, d in reversed(prof)]
    o.append('<polygon points="' + " ".join(f"{Z(z):.1f},{Y(y):.1f}" for z, y in poly)
             + '" fill="#cfe0f3" stroke="#111" stroke-width="1.2"/>')
    base, seat = T_LEAF - PRELOAD, T_LEAF - PRELOAD + TUBE_L
    for s in (-1, 1):
        lo, hi = sorted((B + s * TUBE_ID / 2, B + s * TUBE_OD / 2))
        g(base, seat, lo, hi, "#cfe0f3")
    g(seat, seat + BOARD_T, B - 17.5, B + 17.5, "#3a7d44")
    g(-HEAD_H, 0, -HEAD_D / 2, HEAD_D / 2, "#bbb")
    if not UP:
        g(T_LEAF - NUT_GAP - 9, T_LEAF - NUT_GAP, 26, 66, "#f0d9c0", "#c06000")
        text(Z(T_LEAF - NUT_GAP - 11), Y(44), "Z ball nut", "#c06000", "end")
        text(Z(T_LEAF - NUT_GAP - 11), Y(49), "passes here", "#c06000", "end")
    text(Z(T_LEAF + T_PLATE / 2), Y(B - BORE_D / 2 - 14), "end" if UP else "plate", "#555")
    text(Z(T_LEAF + T_PLATE / 2), Y(B - BORE_D / 2 - 18), "plate" if UP else "carriage", "#555")
    text(Z(T_LEAF + 2 * T_PLATE) + 8, Y(-2), "doubler", "#555", "start")
    text(Z(dep + 3.2), Y(B - 27), "strip", "#b06000")
    text(Z(seat - 2), Y(B - 22), "board", "#3a7d44", "end")
    dim_h(Z(T_LEAF), Z(dep), Y(B + 28), f"{DEPTH:.2f}")
    at = (48, 44) if UP else (74, 79)
    text(Z(-6), Y(at[0]), "leaf bends", "#111", "end")
    text(Z(-6), Y(at[1]), f"back {PRELOAD:g}", "#111", "end")

    H = max(Y(Y_LO), Y(B + 28)) + 60
    washers = round(T_LEAF)
    css = ("body{font:15px 'Segoe UI',sans-serif;color:#111;max-width:900px;margin:24px auto;padding:0 16px;background:#fff}"
           "svg text{font:13px 'Segoe UI',sans-serif}table{border-collapse:collapse}td,th{border:1px solid #bbb;padding:4px 10px;text-align:left}"
           "h1{font-size:22px}h2{font-size:17px;margin-top:24px}svg{width:100%;height:auto}@page{margin:12mm}")
    html = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><title>Sensor mount - {TITLE}</title><style>{css}</style></head><body>
<!-- GENERATED by tools/make-sensor-mount.py - edit that, not this -->
<h1>Sensor mount &mdash; {TITLE} (quantity {QTY})</h1>
<p>{INTRO} All dimensions are in mm.</p>
<svg viewBox="0 0 860 {H:.0f}" xmlns="http://www.w3.org/2000/svg">
{chr(10).join(o)}
</svg>
<h2>Made for</h2>
<p><b>{DEPTH:.2f}</b> from the {PLATE}'s {FACE} face, through the 35 hole, to the face of the strip,
with a strip {R("T_FRONT_STRIP"):g} thick. The strip's bolt heads must be sunk flush.{EXTRA}</p>
<h2>Print</h2>
<table>
<tr><th>Material</th><td>PETG</td></tr>
<tr><th>Position</th><td>Flat on the bed as the file loads, tube up, no supports</td></tr>
<tr><th>Fill</th><td>100 %</td></tr>
<tr><th>Leaf</th><td>{T_LEAF:g} thick, {LEAF_L:g} long</td></tr>
<tr><th>Tube</th><td>{TUBE_L:.2f} from the leaf to the board. It leans {TILT:.1f}&deg; toward the bolts, and stands square once it is pressed back</td></tr>
</table>
<h2>Hardware, each mount</h2>
<table>
<tr><td>2</td><td>M5 &times; 25 low profile flange head, in place of the middle two doubler bolts</td></tr>
<tr><td>{2 * washers}</td><td>M5 flat washers, &#248;10 &times; 1</td></tr>
<tr><td>2</td><td>M2 &times; 10 socket head, for the board</td></tr>
<tr><td>2</td><td>Runners on the board, {STANDOFF:g} from the board's face to the strip</td></tr>
{TIE}</table>
<h2>Fit</h2>
<ol>
<li>Set the board on the two pegs, chip facing away from the tube, and drive the two M2 screws into the pegs. Snug only.</li>
<li>{CABLE}</li>
<li>Pass the tube through the 35 hole from the {FACE} side, with the tube {"above" if UP else "below"} the bolts.</li>
<li>Drop {"three" if washers == 3 else "two"} washers into each large hole. The bolts must clamp on the washers, not on the plastic.</li>
<li>Fit the two M5 &times; 25 bolts, with the tube centered in the 35 hole before you tighten them. The strip pushes the tube back about {PRELOAD:g} as they go down.</li>
{LAST}
</ol>
</body></html>
"""
    (OUT / f"sensor-mount-{NAME}.html").write_text(html, encoding="utf-8", newline="\n")


WORDS = {
    "end-plate": dict(
        TITLE="X end plate", PLATE="end plate", FACE="inboard", QTY=2, EXTRA="",
        INTRO="One printed part. The same print fits both end plates.",
        TIE="<tr><td>1</td><td>Small cable tie</td></tr>\n",
        CABLE="Plug in the cable and lead it out through the tube.",
        LAST="<li>Tie the cable at the two slots, with slack between the tie and the tube.</li>\n"
             "<li>Move X to that end by hand, slowly, and check the carriage clears the leaf, the tube and the cable.</li>"),
    "x-carriage": dict(
        TITLE="X carriage", PLATE="carriage plate", FACE="front", QTY=1,
        EXTRA=f" The gap between the plate and the underside of the Z ball nut's housing must be at least 5; "
              f"the drawing has {NUT_GAP:.1f}.",
        INTRO="One printed part. The leaf is thin so the Z ball nut can pass over it.",
        TIE="",
        CABLE=f"Plug in the cable and lead it down and out through the gap in the tube, flat against the plate. "
              f"The cable can be at most {CABLE_H:g} thick, because the Z ball nut passes over it.",
        LAST="<li>Lead the cable down the plate and out beside the BF12, and fix it to the plate there.</li>\n"
             "<li>Turn the Z screw by hand over its whole travel, and check the ball nut clears the bolt heads, the leaf and the cable.</li>"),
}


if __name__ == "__main__":
    good = True
    OUT.mkdir(exist_ok=True)
    for name in VARIANTS:
        configure(name)
        globals().update(WORDS[name])
        print(f"{name}: depth {DEPTH:.2f}  bolts to bore {B:g}  tube {TUBE_L:.2f}  "
              f"push {FORCE:.2f} N at {PRELOAD:g}  tilt {TILT:.2f} deg")
        part = build()
        if not checks(part):
            good = False
            print("  NOT WRITTEN")
            continue
        n = write_stl(part, OUT / f"sensor-mount-{name}.stl")
        sheet()
        print(f"  wrote {n} triangles, {part.volume()/1000:.1f} cm3")
    sys.exit(0 if good else "checks failed")
