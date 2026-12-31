#!/usr/bin/env python3
"""The clamp that holds the overhead sleeve at the top of a post behind the machine, clear of the X drag chain.

    python tools/make-sleeve-clamp.py [--sleeve MM] [--reach MM]      needs manifold3d, numpy, matplotlib

Two halves, two M5 x 16 or x 20 with nuts, and two screws into the FLAT face of any post 3/4 in or wider (#10 wood
screws or M5). Three low ribs grip the sleeve; the halves stop 2 mm apart, so a slim sleeve can still be
held. The flare at the top lets it swing with X and Y without a sharp bend.

FRAME: x across, y out from the post's face, z up, z 0 = underside of the clamp. The halves are written
upside down, the way they print: wide mouth on the bed, no supports.
"""
import argparse, math, os, struct
import numpy as np
from manifold3d import Manifold, CrossSection
ap = argparse.ArgumentParser()
ap.add_argument('--sleeve', type=float, default=25.0, help='outside of the sleeve with all lines in it, mm')
ap.add_argument('--reach', type=float, default=34.0, help='middle of the sleeve in front of the post, mm')
a = ap.parse_args()
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'machine', 'sleeve-clamp'); os.makedirs(OUT, exist_ok=True)
R, Y = a.sleeve/2, a.reach
RIB, GAP, WALL, GRIP = 1.0, 2.0, 4.0, 30.0
R_TOP, A_TOP, R_BOT, A_BOT = 35.0, 48.0, 12.0, 45.0
PLATE_W, PLATE_T, HOLES, LOW = 40.0, 8.0, (-12, -40), -52.0

def box(x0, x1, y0, y1, z0, z1): return Manifold.cube([x1-x0, y1-y0, z1-z0]).translate([x0, y0, z0])
def lathe(p):
    c = CrossSection([p]); c = c if c.area() > 0 else CrossSection([p[::-1]])
    return Manifold.revolve(c, 160).translate([0, Y, 0])
z1 = R_BOT*math.sin(math.radians(A_BOT)); z2 = z1+GRIP; TOP = z2 + R_TOP*math.sin(math.radians(A_TOP))
prof = [(R+R_BOT*(1-math.cos(t)), z1-R_BOT*math.sin(t)) for t in np.radians(np.linspace(A_BOT, 0, 12))]
grip = []
for zc in (z1+6, z1+15, z1+24):                                   # ribs, sloped both ways
    grip += [(R, zc-2.5), (R-RIB, zc-.5), (R-RIB, zc+.5), (R, zc+2.5)]
flare = [(R+R_TOP*(1-math.cos(t)), z2+R_TOP*math.sin(t)) for t in np.radians(np.linspace(0, A_TOP, 30))]
line = prof+grip+flare
bore = lathe([(0, -1), (line[0][0], -1)] + line + [(line[-1][0], TOP+1), (0, TOP+1)])
skin = lathe([(0, 0)] + [(r+WALL, z) for r, z in prof+flare] + [(0, TOP)])
ear = R+WALL+15; bx = R+WALL+7.5; zb = z1+GRIP/2
ears = box(-ear, ear, Y-9, Y+6, 0, TOP)
ribs = Manifold()
for s in (-1, 1):
    x = s*(PLATE_W/2-2.5)
    ribs += Manifold.hull_points([(x+dx, y, z) for dx in (-2.5, 2.5) for y, z in ((PLATE_T-1, -45), (PLATE_T-1, TOP), (Y, 0), (Y, TOP))])
cut = Manifold()
hexa = CrossSection([[(8.3/math.sqrt(3)*math.cos(k*math.pi/3), 8.3/math.sqrt(3)*math.sin(k*math.pi/3)) for k in range(6)]])
for s in (-1, 1):
    cut += Manifold.cylinder(100, 2.75, quality=48).rotate([90, 0, 0]).translate([s*bx, Y+50, zb])
    cut += Manifold.extrude(hexa, 30).rotate([90, 0, 0]).translate([s*bx, Y-9+4.2, zb])      # nut, from behind
for z in HOLES: cut += Manifold.cylinder(40, 2.75, quality=48).rotate([-90, 0, 0]).translate([0, -5, z])
plate = box(-PLATE_W/2, PLATE_W/2, 0, PLATE_T, LOW, TOP)
body = skin+ears+ribs
back = (body ^ box(-200, 200, 0, Y-GAP/2, -200, 300)) + plate - bore - cut
front = (body ^ box(-200, 200, Y+GAP/2, 200, -200, 300)) - bore - cut

def save(m, name):
    m = m.rotate([180, 0, 0]); m = m.translate([0, 0, -m.bounding_box()[2]]); g = m.to_mesh(); v = g.vert_properties[:, :3]; t = g.tri_verts
    with open(os.path.join(OUT, name), 'wb') as f:
        f.write(b'\0'*80 + struct.pack('<I', len(t)))
        for q in v[t]:
            n = np.cross(q[1]-q[0], q[2]-q[0]); n = n/(np.linalg.norm(n) or 1); f.write(struct.pack('<12fH', *n, *q.reshape(-1), 0))
    b = m.bounding_box(); print(name, 'size', [round(b[i+3]-b[i], 1) for i in range(3)], 'cm3', round(m.volume()/1000, 1), 'pieces', len(m.decompose()))
save(back, 'sleeve-clamp-back.stl'); save(front, 'sleeve-clamp-front.stl')
b = (back+front).bounding_box()
print('bore', 2*R, 'at the ribs', 2*(R-RIB), 'mouth', round(2*flare[-1][0], 1), 'front to back', round(b[4]-b[1], 1), 'top over the upper screw', round(TOP-HOLES[0], 1))
sl = Manifold.cylinder(300, R-RIB, quality=96).translate([0, Y, -150])
print('halves overlap', round((back^front).volume(), 3), '| straight sleeve at rib size cuts into the clamp', round((sl^(back+front)).volume(), 3))
for z in HOLES:                                                    # driver, 10 mm round, straight in from the front
    print('screwdriver to the hole at', z, 'blocked by, mm3:', round((Manifold.cylinder(150, 5).rotate([-90, 0, 0]).translate([0, PLATE_T+.01, z]) ^ back).volume(), 2))
for s in (-1, 1): print('nut pocket floor, mm:', round(float((back ^ box(s*bx+3.2, s*bx+3.3, 0, Y, zb-.05, zb+.05)).bounding_box()[4]-(Y-9+4.2)), 2))

import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
post = box(-19, 19, -38, 0, -120, TOP-8); demo = Manifold.cylinder(TOP+75, R-RIB, quality=64).translate([0, Y, -60])
fig = plt.figure(figsize=(15, 8)); L = np.array([.5, .55, .67])
for i, (el, az) in enumerate(((20, 50), (4, 0))):
    ax = fig.add_subplot(1, 2, i+1, projection='3d', proj_type='ortho'); P, C = [], []
    for m, c in ((post, (.85, .68, .45)), (demo, (.25, .25, .25)), (back, (.3, .8, .35)), (front, (.25, .5, .85))):
        g = m.to_mesh(); q = g.vert_properties[:, :3][g.tri_verts]; n = np.cross(q[:, 1]-q[:, 0], q[:, 2]-q[:, 0]); n /= np.linalg.norm(n, axis=1)[:, None]+1e-12
        P.append(q); C.append(np.clip(np.array(c)[None]*(.55+.45*np.clip(n@L, 0, 1))[:, None], 0, 1))
    ax.add_collection3d(Poly3DCollection(np.concatenate(P), facecolors=np.concatenate(C), edgecolors='none'))
    ax.set_xlim(-90, 90); ax.set_ylim(-70, 110); ax.set_zlim(-100, 80); ax.set_box_aspect((1, 1, 1), zoom=1.5); ax.view_init(el, az); ax.set_axis_off()
plt.tight_layout(); plt.savefig(os.path.join(OUT, 'sleeve-clamp.png'), dpi=80)
