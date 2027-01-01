#!/usr/bin/env python3
"""The saddle that holds up the overhead sleeve where the tensioner hangs, in place of a 2 1/2 in duct elbow.

    python tools/make-sleeve-saddle.py [--channel MM] [--bend MM]      needs manifold3d, numpy, matplotlib

One piece. The sleeve lies in an open channel, so it goes in and out with nothing unplugged. A loop of cord
runs in a groove under the middle and up both sides, in through an eye in each ear, and on up to the tensioner.
It cannot slide along the saddle, the floor carries the load, and the eyes are above the sleeve, so it hangs the
right way up and can still tip as the gantry moves. Two 3/4 in hook-and-loop straps through the slots keep the sleeve in.
The bend is for the spindle cable (about 10 times its diameter); the 8 mm coolant tubing bends far tighter.

FRAME: x along the sleeve, y across, z up; the middle of the bend is at x 0, z 0, so the sleeve's middle is at z BEND.
It prints standing on its flat bottom, no supports.
"""
import argparse, math, os, struct
import numpy as np
from manifold3d import Manifold, CrossSection, JoinType, OpType
ap = argparse.ArgumentParser()
ap.add_argument('--channel', type=float, default=30.0, help='width of the channel, mm')
ap.add_argument('--bend', type=float, default=120.0, help='bend of the middle of the sleeve, mm')
a = ap.parse_args()
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'machine', 'sleeve-saddle'); os.makedirs(OUT, exist_ok=True)
B, R = a.bend, a.channel/2
HALF, FLARE_L, FLARE_R = 80.0, 25.0, 60.0      # half the length along the bend; the flare at each end and its curve
WALL, TOP, FLOOR = 3.0, 12.0, 3.0              # side walls; their height above the sleeve's middle; least floor
EAR_W, EAR_T, EAR_H, HOLE = 20.0, 6.5, 26.0, 6.0
CORD_W, CORD_D = 6.0, 3.5                      # the groove for the hanging cord
STRAP, STRAP_T = 22.0, 4.5

def grow(s):                                   # how much the channel opens up, s mm along the bend from the middle
    t = max(0.0, abs(s)-(HALF-FLARE_L)); return FLARE_R-math.sqrt(FLARE_R**2-t*t)
def at(s, v): q = s/B; return (B+v)*math.sin(q), (B+v)*math.cos(q)
def ring(s, r, high):                          # round-bottomed slot across the sleeve at s, open upward
    p = [(r*math.cos(t), r*math.sin(t)) for t in np.linspace(-math.pi, 0, 33)] + [(r, high), (-r, high)]
    return [(at(s, v)[0], y, at(s, v)[1]) for y, v in p]
def sweep(r, high, lo, hi, n):
    st = np.linspace(lo, hi, n); m = []
    for p, q in zip(st[:-1], st[1:]): m.append(Manifold.hull_points(ring(p, r(p), high)+ring(q, r(q), high)))
    return Manifold.batch_boolean(m, OpType.Add)
over = HALF+12
channel = sweep(lambda s: R+grow(s), 60, -over, over, 57)

st = np.linspace(-HALF, HALF, 57)
edge = [(at(s, -(R+grow(s)))[0], R+grow(s)+WALL) for s in st]; XE = edge[-1][0]
def area(p): c = CrossSection([p]); return c if c.area() > 0 else CrossSection([p[::-1]])
plan = area(edge+[(x, -y) for x, y in edge[::-1]])
plan = plan.offset(-3, JoinType.Round, 2, 48).offset(3, JoinType.Round, 2, 48)
BASE = at(HALF, -(R+grow(HALF)))[1]-FLOOR
lid = area([(-XE-5, BASE)]+[at(s, TOP) for s in np.linspace(-HALF-12, HALF+12, 61)]+[(XE+5, BASE)])
def across(c, w): return Manifold.extrude(c, w).rotate([90, 0, 0]).translate([0, w/2, 0])
body = Manifold.extrude(plan, 200).translate([0, 0, BASE]) ^ across(lid, 200)
ear = CrossSection([[(-EAR_W/2, B-10), (EAR_W/2, B-10), (EAR_W/2, B+EAR_H-EAR_W/2), (-EAR_W/2, B+EAR_H-EAR_W/2)]]) + CrossSection.circle(EAR_W/2, 64).translate((0, B+EAR_H-EAR_W/2))
YO = R+EAR_T
body += Manifold.cube([EAR_W, 2*YO, B-BASE], False).translate([-EAR_W/2, -YO, BASE]) + across(ear, 2*YO)
body -= channel
body -= across(CrossSection.circle(HOLE/2, 48).translate((0, B+EAR_H-EAR_W/2)), 200)
for s in (-1, 1):
    x0, z0 = at(s*33, 4); q = s*33/B
    slot = across(CrossSection([[(-STRAP/2, -STRAP_T/2), (STRAP/2, -STRAP_T/2), (STRAP/2, STRAP_T/2), (-STRAP/2, STRAP_T/2)]]), 200)
    body -= slot.rotate([0, math.degrees(q), 0]).translate([x0, 0, z0])
h = B-R-FLOOR-1-CORD_D-BASE                   # lighten it: a tent-shaped tunnel across, self-supporting
body -= across(CrossSection([[(-h-8, BASE-1), (h+8, BASE-1), (7, BASE+h), (-7, BASE+h)]]), 200)
eye = B+EAR_H-EAR_W/2; roof = BASE+h
def bar(y0, y1, z0, z1): return Manifold.cube([CORD_W, y1-y0, z1-z0]).translate([-CORD_W/2, y0, z0])
body -= bar(-50, 50, roof-1, roof+CORD_D)
for s in (-1, 1):
    g = bar(YO-CORD_D, 50, roof-1, eye)
    g += Manifold.hull_points([(x, y, z) for x in (-CORD_W/2, CORD_W/2) for y, z in ((YO-CORD_D-5, roof+CORD_D), (YO-CORD_D, roof+CORD_D+5), (YO-CORD_D, roof+CORD_D))])
    body -= g if s > 0 else g.mirror([0, 1, 0])

def save(m, name):
    m = m.translate([0, 0, -m.bounding_box()[2]]); g = m.to_mesh(); v = g.vert_properties[:, :3]; t = g.tri_verts
    with open(os.path.join(OUT, name), 'wb') as f:
        f.write(b'\0'*80 + struct.pack('<I', len(t)))
        for q in v[t]:
            n = np.cross(q[1]-q[0], q[2]-q[0]); n = n/max(np.linalg.norm(n), 1e-9); f.write(struct.pack('<12fH', *n, *q.ravel(), 0))
    b = m.bounding_box(); print(f"{name}: {b[3]-b[0]:.0f} x {b[4]-b[1]:.0f} x {b[5]-b[2]:.0f} tall, {m.volume()/1000:.0f} cm3, pieces {len(m.decompose())}, {m.status()}")
save(body, 'sleeve-saddle.stl')

def check(what, ok, detail): print('PASS' if ok else 'FAIL', what, f'[{detail}]')
def tube(r, drop, bend=B):                     # the sleeve lying in it, running on straight past both ends
    c = bend; m = []; P = []
    for s in np.linspace(-HALF, HALF, 41): q = s/B; P.append((np.array(at(s, -drop)), q))
    e = P[-1]; P.append((e[0]+80*np.array([math.cos(e[1]), -math.sin(e[1])]), e[1])); e = P[0]; P.insert(0, (e[0]-80*np.array([math.cos(e[1]), -math.sin(e[1])]), e[1]))
    R_ = [[(p[0]+r*math.sin(t)*math.sin(q), r*math.cos(t), p[1]+r*math.sin(t)*math.cos(q)) for t in np.linspace(0, 2*math.pi, 32, endpoint=False)] for p, q in P]
    return Manifold.batch_boolean([Manifold.hull_points(x+y) for x, y in zip(R_[:-1], R_[1:])], OpType.Add)
for d in (25, 29):
    t = tube(d/2, R-d/2-.3); v = (t ^ body).volume(); check(f'{d} mm sleeve lies in it', v < 1, f'overlap {v:.2f} mm3')
    v = max((t.translate([0, 0, z]) ^ body).volume() for z in (3, 8, 15, 25, 40)); check(f'{d} mm sleeve lifts straight out', v < 1, f'{v:.2f}')
m = body.translate([0, 0, -BASE]).to_mesh(); q = m.vert_properties[:, :3][m.tri_verts].astype(float); N = np.cross(q[:, 1]-q[:, 0], q[:, 2]-q[:, 0]); A = np.linalg.norm(N, axis=1); N = N/np.maximum(A, 1e-12)[:, None]
steep = (N[:, 2] < -.72) & (q[:, :, 2].min(1) > .05) & (A > 1e-3)
print('faces needing a bridge, by height:', sorted({(round(float(z)), ) [0] for z in q[steep][:, :, 2].mean(1)}), f'total {A[steep].sum()/2:.0f} mm2')
print(f'floor over the cord {B-R-roof-CORD_D:.1f} thick; wall behind the side groove {EAR_T-CORD_D:.1f}; eyes {eye-B:.0f} above the middle of the sleeve, {2*YO:.0f} wide over the ears')
cord = Manifold.batch_boolean([Manifold.hull_points([(1.5*math.cos(t)+0, y+1.5*math.sin(t)*u, z+1.5*math.sin(t)*w) for t in np.linspace(0, 6.28, 16) for (y, z), u, w in ((p, 0, 1), (q, 0, 1), (p, 1, 0), (q, 1, 0))])
    for p, q in (((-YO+CORD_D-4, roof+1.7), (YO-CORD_D+4, roof+1.7)), ((YO-CORD_D+1.7, roof+1.7), (YO-CORD_D+1.7, eye)), ((-YO+CORD_D-1.7, roof+1.7), (-YO+CORD_D-1.7, eye)))], OpType.Add)
v = (cord ^ body).volume(); check('a 3 mm cord fits the groove all the way round', v < 2, f'{v:.2f}')
v = min((cord.translate([d, 0, 0]) ^ body).volume() for d in (-4, 4)); check('and cannot slide along the saddle', v > 20, f'{v:.0f}')

import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
fig = plt.figure(figsize=(20, 9))
for i, (el, az) in enumerate(((28, -55), (-22, -60))):
    ax = fig.add_subplot(121+i, projection='3d')
    for mm, col in ((body, (.15, .7, .45)), (tube(12.5, R-12.5-.3), (.3, .3, .33))):
        if i == 0 and col[0] == .3: continue
        g = mm.to_mesh(); q = g.vert_properties[:, :3][g.tri_verts]; n = np.cross(q[:, 1]-q[:, 0], q[:, 2]-q[:, 0]); n /= np.maximum(np.linalg.norm(n, axis=1), 1e-9)[:, None]
        s = .35+.65*np.clip(n@np.array([.3, -.6, .74]), 0, 1); ax.add_collection3d(Poly3DCollection(q, facecolors=np.c_[col[0]*s, col[1]*s, col[2]*s]))
    ax.set_xlim(-80, 80); ax.set_ylim(-80, 80); ax.set_zlim(B-90, B+70); ax.view_init(el, az); ax.set_box_aspect((1, 1, 1)); ax.set_axis_off()
plt.tight_layout(); plt.savefig(os.path.join(OUT, 'sleeve-saddle.png'), dpi=65)
