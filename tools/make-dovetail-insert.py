#!/usr/bin/env python3
"""The dovetail insert for the stepper hat, with the fit as one number.

    python tools/make-dovetail-insert.py [--gap MM]      needs manifold3d, numpy

Same part as his MountPoint in machine/cable-ring/MountPoint.3mf, which has a 0.14 mm gap a side. That
one FITS once the bulge at its first layers is sanded off (his, 2026-12-30): print this only if a
looser one is wanted. The gap is measured square to each face that slides: both flanks and the back.
"""
import argparse, math, os, struct
import numpy as np
from manifold3d import Manifold, CrossSection
ap = argparse.ArgumentParser(); ap.add_argument('--gap', type=float, default=0.25); g = ap.parse_args().gap
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'machine', 'cable-ring')
FRONT, BACK = -40.083, -30.223                   # the insert's face, and the back wall of the slot
N, DL, DR = (0.894427, 0.447214), 27.545, 27.840 # the slot's flanks: normal and distance, left and right
y1 = BACK - g
def left(y):  return -((DL - g) + N[1]*y)/N[0]
def right(y): return ((DR - g) + N[1]*y)/N[0]
pts = [(left(FRONT), FRONT), (right(FRONT), FRONT), (right(y1), y1), (left(y1), y1)]
c = CrossSection([pts]); body = Manifold.extrude(c if c.area() > 0 else CrossSection([pts[::-1]]), 60)
for z in (11, 50):                               # M5, button heads: 10 wide, floor where he has it
    body -= Manifold.cylinder(30, 2.75, quality=64).rotate([-90, 0, 0]).translate([0, FRONT-5, z])
    body -= Manifold.cylinder(20, 5.0, quality=64).rotate([-90, 0, 0]).translate([0, -34.62, z])
m = body.translate([0, -FRONT, 0]).to_mesh(); v, t = m.vert_properties[:, :3], m.tri_verts
name = f'dovetail-insert-{g:.2f}.stl'
with open(os.path.join(OUT, name), 'wb') as f:
    f.write(b'\0'*80 + struct.pack('<I', len(t)))
    for q in v[t]:
        n = np.cross(q[1]-q[0], q[2]-q[0]); n = n/(np.linalg.norm(n) or 1); f.write(struct.pack('<12fH', *n, *q.reshape(-1), 0))
print(name, 'front', [round(p[0], 2) for p in pts[:2]], 'back', [round(p[0], 2) for p in pts[2:]], 'thick', round(y1-FRONT, 2), 'pocket', round(y1+34.62, 2), 'pieces', len(body.decompose()))
