#!/usr/bin/env python3
"""The holster that holds the Xbox controller on the front panel of the torsion box.

    python tools/make-xbox-holster.py [--lean DEG] [--tri FILE]      needs manifold3d, numpy, matplotlib

One piece, two #8 or #10 flat head wood screws. It fits BETWEEN the grips: the middle of the controller's
underside sits in a shallow seat, the battery door leans on the wall behind it, and a low lip stops it sliding
out. Nothing comes near the sticks, buttons or triggers. Lift about 1/2 in and it comes out.

FRAMES: the controller's own: x across, y out from the battery door, z up from the underside of the middle.
The holster's: x across, y out from the panel, z up. The controller leans back by --lean.
The part is written on its side, the way it prints: no supports, layers running with the load.

--tri is the squared-up scan (n x 3 x 3 .npy, controller frame), used only to check the fit. The scan used was a
Series X controller (1914); his is the One S (1708), so the seat is loose.
"""
import argparse, math, os, struct
import numpy as np
from manifold3d import Manifold, CrossSection, Mesh, JoinType
ap = argparse.ArgumentParser()
ap.add_argument('--lean', type=float, default=20.0, help='how far the controller leans back, degrees')
ap.add_argument('--tri', help='scan to check the fit against')
a = ap.parse_args()
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'machine', 'xbox-holster'); os.makedirs(OUT, exist_ok=True)
L = math.radians(a.lean); CO, SI = math.cos(L), math.sin(L)

WIDE, WALL, BASE, PLAY = 60.0, 6.0, 6.0, 1.0
LIP, TALL, FACE_GAP = 4.0, 58.0, 2.5           # lip and back wall, above the seat; lip to the sloping face
BEVEL = 2.0                                   # on the upright edges of the back wall
PANEL = 36.0                                   # panel to the battery door, at the seat: grips + 3 to spare
SCREW_X, SCREW_Z, SHANK, HEAD = 13.0, 58.0, 5.0, 11.0   # two, side by side, high up: the load pulls on the top

def w(y, z): return (y*CO - z*SI + PANEL, y*SI + z*CO)          # controller -> holster
def poly(p):
    c = CrossSection([p]); return c if c.area() > 0 else CrossSection([p[::-1]])
def soft(c, r): return c.offset(-r, JoinType.Round, 2, 48).offset(2*r, JoinType.Round, 2, 48).offset(-r, JoinType.Round, 2, 48)

face = lambda z: 16.0 + 0.40*z                                  # the front of the body, near the bottom
seat = poly([w(-PLAY*.3, -PLAY), w(face(0)+FACE_GAP, -PLAY), w(face(LIP+30)+FACE_GAP, LIP+30), w(face(LIP+30)+FACE_GAP, 120), w(-PLAY*.3, 120)])
seat = seat.offset(-3.5, JoinType.Round, 2, 48).offset(3.5, JoinType.Round, 2, 48)
low = w(0, -PLAY-WALL)[1] - 14
top = w(0, TALL)[1]
outer = poly([(0, low), (0, top), w(-PLAY*.3, TALL), w(-PLAY*.3, 0), w(face(LIP)+FACE_GAP, 0), w(face(LIP)+FACE_GAP, LIP),
              w(face(LIP)+FACE_GAP+4.5, LIP), w(face(0)+FACE_GAP+4.5, -PLAY-WALL), (w(0, 0)[0]-20, low), ])
prof = soft(outer - seat, 1.2)
inner = poly([(BASE, low+6), (BASE, top-5), w(-WALL, TALL-5), w(-WALL, -PLAY-WALL), (w(0, 0)[0]-22, low+6)])
inner = inner ^ prof.offset(-WALL, JoinType.Round, 2, 48)
prof = prof - inner.offset(-3, JoinType.Round, 2, 48).offset(3, JoinType.Round, 2, 48)
prof = prof.translate([0, -low]); 
def w2(y, z): p = w(y, z); return (p[0], p[1]-low)

def up(c, wide): # profile (y, z) -> solid across x
    return Manifold.extrude(c, wide).transform(np.array([[0, 0, 1, -wide/2], [1, 0, 0, 0], [0, 1, 0, 0]], float))
body = up(prof, WIDE)
for x in (-SCREW_X, SCREW_X):
    body -= Manifold.cylinder(200, SHANK/2, quality=48).rotate([-90, 0, 0]).translate([x, -5, SCREW_Z])
    body -= Manifold.cylinder(3.0, SHANK/2, HEAD/2, quality=48).rotate([-90, 0, 0]).translate([x, BASE-3.0, SCREW_Z])
    body -= Manifold.cylinder(200, HEAD/2, quality=48).rotate([-90, 0, 0]).translate([x, BASE-.01, SCREW_Z])
slim = up(prof, 10)
# the grips come close to the upright edges of the back wall: bevel those, so the seat can fill the space between
for s in (-1, 1):
    c = poly([(s*(WIDE/2-BEVEL), 1), (s*(WIDE/2+2), 1), (s*(WIDE/2+2), -PLAY*.3-BEVEL-2), (s*(WIDE/2-BEVEL), -PLAY*.3)])
    body -= Manifold.extrude(c, TALL+30).translate([0, 0, 1]).rotate([a.lean, 0, 0]).translate([0, PANEL, -low])

def save(m, name):
    m = m.rotate([0, 90, 0]); m = m.translate([0, 0, -m.bounding_box()[2]]); g = m.to_mesh(); v = g.vert_properties[:, :3]; t = g.tri_verts
    with open(os.path.join(OUT, name), 'wb') as f:
        f.write(b'\0'*80 + struct.pack('<I', len(t)))
        for q in v[t]:
            n = np.cross(q[1]-q[0], q[2]-q[0]); n = n/max(np.linalg.norm(n), 1e-9)
            f.write(struct.pack('<12fH', *n, *q.ravel(), 0))
    b = m.bounding_box(); print(f"{name}: {b[3]-b[0]:.0f} x {b[4]-b[1]:.0f} x {b[5]-b[2]:.0f} tall, {m.volume()/1000:.0f} cm3, pieces {len(m.decompose())}")
print('problems:', body.status(), slim.status()); save(body, 'xbox-holster.stl'); save(slim, 'fit-test.stl')
if not a.tri: raise SystemExit

# ---- the fit, against the scan
T = np.load(a.tri); V = T.reshape(-1, 3)
W = np.c_[V[:, 0], V[:, 1]*CO - V[:, 2]*SI + PANEL, V[:, 1]*SI + V[:, 2]*CO - low]
u, ix = np.unique(np.round(W, 3), axis=0, return_inverse=True)
con = Manifold(Mesh(vert_properties=u.astype(np.float32), tri_verts=ix.reshape(-1, 3).astype(np.uint32)))
print('scan solid:', con.status(), f'{con.volume()/1000:.0f} cm3')
if con.volume() < 0: raise SystemExit('scan is inside out')
bb = con.bounding_box(); print(f'controller: {bb[1]:.1f} to {bb[4]:.1f} from the panel; {bb[2]:.1f} to {bb[5]:.1f} up, holster 0 to {body.bounding_box()[5]:.1f}')
con = con.simplify(0.05)
def hit(m): return (m ^ body).volume()
def ok(what, v, want=0): print(('PASS ' if (v <= .5) == (want == 0) else 'FAIL ') + f'{what}: overlap {v:.1f} mm3')
ok('hanging where it should', hit(con))
for s in (-1, 1):
    k = 0
    while k < 15 and hit(con.translate([s*(k+.25), 0, 0])) < 1: k += .25
    print(f'slides {k} mm to one side')
ok('with 1 mm of felt behind it', hit(con.translate([0, CO, SI])))
lift = lambda d, f=0: con.translate([0, f*CO-d*SI, f*SI+d*CO])
for d in (2, 4, 8, 14, 30, 60): ok(f'lifted {d} mm along the lean', hit(lift(d)))
for d, f in ((9, 4), (9, 15), (9, 40)): ok(f'lifted {d}, pulled out {f}', hit(lift(d, f)))
ok('pulled out without lifting is stopped', hit(lift(0, 6)), 1)
ok('dropping through is stopped', hit(lift(-3)), 1)
print(f'nearest gap when seated: {con.min_gap(body, 10):.2f} mm')
for n, k in (('3% bigger', 1.03), ('3% smaller', .97)):
    sc = np.c_[V[:, 0]*k, (V[:, 1]*k)*CO - V[:, 2]*k*SI + PANEL, V[:, 1]*k*SI + V[:, 2]*k*CO - low]
    u, ix = np.unique(np.round(sc, 3), axis=0, return_inverse=True); ok('a controller '+n, hit(Manifold(Mesh(vert_properties=u.astype(np.float32), tri_verts=ix.reshape(-1, 3).astype(np.uint32)))))
# moving parts sit on the face above z 7; they must stay away from the holster however it is pushed against the lip
parts = con ^ up(poly([w2(face(7)+1, 7), w2(70, 7), w2(70, 110), w2(face(110)+1, 110)]), 200)
parts = [p for p in parts.decompose() if p.volume() > 20]
for what, d, f in (('seated', 0, 0), ('settled 1 mm down', -1, 0), ('settled and slid out against the lip', -1, 2.5)):
    print(f'sticks, D-pad and buttons to the holster, {what}: {min(p.translate([0, f*CO-d*SI, f*SI+d*CO]).min_gap(body, 40) for p in parts):.1f} mm')

import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
fig = plt.figure(figsize=(20, 9)); ax = fig.add_subplot(121)
for x, col in ((0, '#444'), (20, '#999'), (60, '#c96')):

    for q in W.reshape(-1, 3, 3)[(W.reshape(-1, 3, 3)[:, :, 0].min(1) < x) & (W.reshape(-1, 3, 3)[:, :, 0].max(1) >= x)]:
        d = q[:, 0]-x; e = [q[i]+(q[j]-q[i])*d[i]/(d[i]-d[j]) for i, j in ((0, 1), (1, 2), (2, 0)) if d[i]*d[j] < 0]
        if len(e) == 2: ax.plot([e[0][1], e[1][1]], [e[0][2], e[1][2]], color=col, lw=1)
for p in prof.to_polygons(): ax.fill(*np.array(p).T, color='#2a7', alpha=.6)
ax.axhline(SCREW_Z, color='r', lw=.6, ls='--')
ax.plot([0, 0], [-40, 105], 'k', lw=3); ax.set_aspect('equal'); ax.grid(alpha=.3); ax.set_title('from the side: panel at 0, green holster, grey controller middle, brown grip')
ax = fig.add_subplot(122, projection='3d'); g = body.to_mesh(); q = g.vert_properties[:, :3][g.tri_verts]; N = np.cross(q[:, 1]-q[:, 0], q[:, 2]-q[:, 0]); N /= np.maximum(np.linalg.norm(N, axis=1), 1e-9)[:, None]
sh = .35+.65*np.clip(N@np.array([.5, .7, .5]), 0, 1); ax.add_collection3d(Poly3DCollection(q, facecolors=np.c_[.15*sh, .65*sh, .45*sh]))
ax.set_xlim(-45, 45); ax.set_ylim(-10, 80); ax.set_zlim(0, 90); ax.view_init(18, 62); ax.set_box_aspect((1, 1, 1))
plt.tight_layout(); plt.savefig(os.path.join(OUT, 'xbox-holster.png'), dpi=65)
