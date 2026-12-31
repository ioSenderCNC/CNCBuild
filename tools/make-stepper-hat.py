#!/usr/bin/env python3
"""The stepper hat (motor cover) with thicker walls than his 1.6 mm one, which broke 2026-12-31.

    python tools/make-stepper-hat.py [--wall MM]      needs manifold3d, numpy

Reads his StepperHat from machine/cable-ring/StepperHat.3mf and adds the thickness on the OUTSIDE, so
the inside, the openings and the locks for the connector insert are exactly his. Two things follow:
- the motor touches the wall behind the dovetail slot, so the slot moves out with the front face; its
  shape does not change, his insert fits as before. The ring ends up that much further out and higher.
- the two horns beside the slot, hollow in his, are solid: they carry the ring.

Prints like his: the closed end on the bed, no supports.
"""
import argparse, os, struct, zipfile
import xml.etree.ElementTree as ET
import numpy as np
from manifold3d import Manifold, Mesh, CrossSection, JoinType
ap = argparse.ArgumentParser(); ap.add_argument('--wall', type=float, default=3.0); W = ap.parse_args().wall
OLD, BACK, SLOT = 1.6, -28.62, -30.22        # his wall; inside face behind the slot; back of the slot
ADD = W - OLD; assert ADD > 0
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'machine', 'cable-ring')

def read(name, file):
    root = ET.fromstring(zipfile.ZipFile(os.path.join(OUT, file)).read('3D/3dmodel.model'))
    for o in root.iter():
        if o.tag.endswith('}object') and o.get('name') == name:
            v = np.array([[float(p.get(k)) for k in 'xyz'] for p in o.iter() if p.tag.endswith('}vertex')])
            t = np.array([[int(p.get(k)) for k in ('v1', 'v2', 'v3')] for p in o.iter() if p.tag.endswith('}triangle')])
            m = Mesh(v.astype(np.float32), t.astype(np.uint32)); m.merge(); return Manifold(m)
    raise SystemExit('no body ' + name)
def box(x0, x1, y0, y1, z0, z1): return Manifold.cube([x1-x0, y1-y0, z1-z0]).translate([x0, y0, z0])
def up(c, z0, z1): return Manifold.extrude(c, z1-z0).translate([0, 0, z0])

hat, insert = read('StepperHat', 'StepperHat.3mf'), read('MountPoint', 'MountPoint.3mf')
H = hat.bounding_box()[5]
outline = CrossSection([max(hat.slice(30.).to_polygons(), key=lambda p: CrossSection([p]).area())])   # slot cut out of it
assert abs((up(outline, 0, H) + hat).volume() - up(outline, 0, H).volume()) < 5, 'the outside is not straight'
front = outline.bounds()[1]
slot = CrossSection.square([44, SLOT-front+.02]).translate([-22, front]) - outline
slot = max(slot.decompose(), key=lambda c: c.area())
whole = outline + slot.offset(.01, JoinType.Miter)
inside = up(whole, 0, H) - hat - up(slot.offset(.02, JoinType.Miter), -1, H+1)
inside = inside ^ box(-99, 99, BACK, 99, 0, H)                   # the horns become solid
inside = max(inside.decompose(), key=lambda m: m.volume())        # not the hairlines at the rounded corners
floor = CrossSection([p for p in inside.slice(.8).to_polygons()])  # openings in the closed end
out = up(whole.offset(ADD, JoinType.Round, 2, 96), -ADD, H)
new = out - inside - up(floor, -ADD-1, .8)
new -= up(slot.translate([0, -ADD]) + (slot.translate([0, -ADD-1]) ^ CrossSection.square([99, 99]).translate([-49, front-ADD-99])), -ADD-1, H+1)
new = max(new.decompose(), key=lambda m: m.volume())

m = new.translate([0, 0, ADD]).to_mesh(); v, t = m.vert_properties[:, :3], m.tri_verts
name = f'stepper-hat-{W:g}mm.stl'
with open(os.path.join(OUT, name), 'wb') as f:
    f.write(b'\0'*80 + struct.pack('<I', len(t)))
    for q in v[t]:
        n = np.cross(q[1]-q[0], q[2]-q[0]); n = n/(np.linalg.norm(n) or 1); f.write(struct.pack('<12fH', *n, *q.reshape(-1), 0))
b = new.bounding_box()
print(name, 'size', [round(b[i+3]-b[i], 1) for i in range(3)], 'cm3', round(new.volume()/1000, 1), 'was', round(hat.volume()/1000, 1))
print('new material inside his cavity, mm3:', round((new ^ inside).volume(), 2))
moved = insert.translate([0, -ADD, 0])
print('insert in the moved slot, overlap mm3:', round((moved ^ new).volume(), 2), '| in his:', round((insert ^ hat).volume(), 2))
for d in (.10, .20):                                             # the play must be his: same touch when pushed
    print(' pushed', d, 'mm each way:', [(round((moved.translate([x*d, y*d, 0]) ^ new).volume(), 1), round((insert.translate([x*d, y*d, 0]) ^ hat).volume(), 1)) for x, y in ((1, 0), (-1, 0), (0, 1), (0, -1))], '(new, his)')
