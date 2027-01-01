#!/usr/bin/env python3
"""The cable ring on top of the Z stepper: a split trumpet the overhead sleeve slides through.

    python -m pip install manifold3d numpy matplotlib
    python tools/make-cable-ring.py [--hole MM]

Reads machine/cable-ring/StepperHat.3mf (the printed motor cover) and MountPoint.3mf (the dovetail
insert the ring bolts to with two M5 x 16, heads behind the insert) and writes the two halves as STL plus a picture into machine/cable-ring.

FRAME: x across the cover, y out from the insert's face toward the spindle, z up, z 0 = top of
the cover. The halves are written upside down, the way they print: mouth on the bed.
"""
import argparse, math, os, struct, zipfile
import xml.etree.ElementTree as ET
import numpy as np
from manifold3d import Manifold, Mesh, CrossSection

ap = argparse.ArgumentParser()
ap.add_argument('--hole', type=float, default=35.0, help='the sleeve is 25 with all lines in it, but the braid swells when pushed: 29 was too tight to slide')
a = ap.parse_args()
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'machine', 'cable-ring')

REACH = 45.0          # spindle centre in front of the insert's face, his measurement 2026-12-30
# His, 2026-12-30, below the top of the stepper: coolant fittings 85, spindle power connector 95, spindle body 110.
# So with Z up the ring's underside (Z_BOT) is 87 above the fittings and 97 above the connector.
RT = a.hole/2         # throat radius
R_TOP, A_TOP = 50.0, 48.0    # flare the sleeve rolls over; leans up to about 45 degrees
R_BOT, A_BOT = 12.0, 45.0
WALL, THROAT, Z_BOT = 4.0, 8.0, 2.0
PLATE_W = 2*(RT + R_BOT*(1-math.cos(math.radians(A_BOT))) + 1 + 5)   # the braces stand outside the hole, or the sleeve catches on them
PLATE_T, GAP, NUT = 8.0, 0.6, 4.2
FACE = 40.08          # insert face in the 3MF, at y = -FACE

def read(name, file):
    root = ET.fromstring(zipfile.ZipFile(os.path.join(OUT, file)).read('3D/3dmodel.model'))
    for o in root.iter():
        if o.tag.endswith('}object') and o.get('name') == name:
            v = np.array([[float(p.get(k)) for k in 'xyz'] for p in o.iter() if p.tag.endswith('}vertex')])
            t = np.array([[int(p.get(k)) for k in ('v1', 'v2', 'v3')] for p in o.iter() if p.tag.endswith('}triangle')])
            v = np.stack([v[:, 0], -FACE - v[:, 1], -v[:, 2]], 1)     # half a turn about x: into our frame
            m = Mesh(v.astype(np.float32), t.astype(np.uint32)); m.merge()
            s = Manifold(m); assert s.volume() > 0, (name, s.status()); return s
    raise SystemExit('no body ' + name)

def box(x0, x1, y0, y1, z0, z1): return Manifold.cube([x1-x0, y1-y0, z1-z0]).translate([x0, y0, z0])
def prism(pts, z0, z1):
    c = CrossSection([pts]); c = c if c.area() > 0 else CrossSection([pts[::-1]])
    return Manifold.extrude(c, z1-z0).translate([0, 0, z0])

hat, insert = read('StepperHat', 'StepperHat.3mf'), read('MountPoint', 'MountPoint.3mf')
XC = 0.165            # middle of the insert
# trumpet: bore profile (r, z), bottom to top
hb, ht = R_BOT*math.sin(math.radians(A_BOT)), R_TOP*math.sin(math.radians(A_TOP))
z1 = Z_BOT + hb; z2 = z1 + THROAT; Z_TOP = z2 + ht
prof = [(RT + R_BOT*(1-math.cos(t)), z1 - R_BOT*math.sin(t)) for t in np.radians(np.linspace(A_BOT, 0, 12))]
prof += [(RT + R_TOP*(1-math.cos(t)), z2 + R_TOP*math.sin(t)) for t in np.radians(np.linspace(0, A_TOP, 30))]
def lathe(p):
    c = CrossSection([p]); c = c if c.area() > 0 else CrossSection([p[::-1]])
    return Manifold.revolve(c, 160).translate([XC, REACH, 0])
bore = lathe([(0, Z_BOT-1), (prof[0][0], Z_BOT-1)] + prof + [(prof[-1][0], Z_TOP+1), (0, Z_TOP+1)])
skin = lathe([(0, Z_BOT)] + [(r+WALL, z) for r, z in prof] + [(0, Z_TOP)])

y0 = GAP
plate = box(XC-PLATE_W/2, XC+PLATE_W/2, y0, PLATE_T, -60, Z_TOP)
pad = box(-10.2, 10.5, 0, y0+.5, -60, 0)     # only this bears on the insert; the rest clears the cover as it slides in
def hexa(af): return [(af/math.sqrt(3)*math.cos(k*math.pi/3), af/math.sqrt(3)*math.sin(k*math.pi/3)) for k in range(6)]
mount = Manifold()
for z in (-11, -50):                          # the insert's two holes, both at x 0
    mount += Manifold.cylinder(30, 2.75, quality=48).rotate([-90, 0, 0]).translate([0, -10, z])
    mount += prism(hexa(8.3), 0, 30).rotate([-90, 0, 0]).translate([0, PLATE_T-NUT, z])
# rests on top of the cover and stops it sliding down; sloped so it prints without support
wedge = Manifold.hull_points([(x, y, z) for x in (XC-PLATE_W/2, XC+PLATE_W/2) for y, z in ((-9.72, 0), (y0+.5, 0), (y0+.5, 10.5))])
ribs = Manifold()
for s in (-1, 1):
    x = XC + s*(PLATE_W/2-2.5)
    ribs += Manifold.hull_points([(x+dx, y, z) for dx in (-2.5, 2.5) for y, z in ((PLATE_T-1, -45), (PLATE_T-1, Z_TOP), (REACH, Z_BOT), (REACH, Z_TOP))])
ear = RT + WALL + 18
ears = box(XC-ear, XC+ear, REACH-6, REACH+6, Z_BOT, Z_TOP)
zb = Z_BOT + 9
bolts = Manifold()
for s in (-1, 1):
    bx = XC + s*(RT+WALL+10.5)
    bolts += Manifold.cylinder(100, 2.75, quality=48).rotate([90, 0, 0]).translate([bx, REACH+50, zb])
    bolts += Manifold.cylinder(30, 5.2, quality=48).rotate([90, 0, 0]).translate([bx, REACH-6, zb])   # nut and driver room behind
    bolts += Manifold.cylinder(30, 5.2, quality=48).rotate([90, 0, 0]).translate([bx, REACH+36, zb])
body = (skin + ears + ribs) - bore - bolts
back = (body ^ box(-200, 200, -200, REACH, -200, 300)) + plate + pad + wedge - bore - bolts - mount
front = (body - box(-200, 200, -200, REACH, -200, 300)) - box(-200, 200, -200, REACH+.0, -200, 300)

def save(m, name):
    m = m.rotate([180, 0, 0]); m = m.translate([0, 0, -m.bounding_box()[2]]); g = m.to_mesh(); v = g.vert_properties[:, :3]; t = g.tri_verts
    with open(os.path.join(OUT, name), 'wb') as f:
        f.write(b'\0'*80 + struct.pack('<I', len(t)))
        for q in v[t]:
            n = np.cross(q[1]-q[0], q[2]-q[0]); n = n/(np.linalg.norm(n) or 1)
            f.write(struct.pack('<12fH', *n, *q.reshape(-1), 0))
    b = m.bounding_box(); print(name, 'size', [round(b[i+3]-b[i], 1) for i in range(3)], 'cm3', round(m.volume()/1000, 1), 'pieces', len(m.decompose()))

save(back, 'cable-ring-back.stl'); save(front, 'cable-ring-front.stl')
print('bore', round(2*RT, 1), 'mouth', round(2*prof[-1][0], 1), 'top of ring above cover', round(Z_TOP, 1), 'bottom', Z_BOT)
print('overlap with the cover, mm3:', round((back ^ hat).volume(), 2), round((front ^ hat).volume(), 2), '| green insert with the cover:', round((insert ^ hat).volume(), 2), '| ring with the insert', round((back ^ insert).volume(), 2), '| halves with each other', round((back ^ front).volume(), 2))
rod = Manifold.cylinder(300, RT-.05, quality=160).translate([XC, REACH, -150])
print('straight rod of the hole size cuts into the ring, mm3:', round((rod ^ (back+front)).volume(), 2))
# lean back: straight run tangent to the flare at each angle
worst = 9e9
for deg in range(5, int(A_TOP)+1, 1):
    t = math.radians(deg); ry = REACH - (RT + R_TOP*(1-math.cos(t))); z = z2 + R_TOP*math.sin(t)
    for s in np.arange(0, 200, 2): worst = min(worst, (z+s*math.cos(t)) if ry - s*math.sin(t) <= 0 else 9e9)
print('leaning back, lowest point over the cover, mm above it:', round(worst, 1))

import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
sleeve = Manifold.cylinder(75, 12.5, quality=48).translate([XC, REACH, -65])
fig = plt.figure(figsize=(16, 8))
L = np.array([.35, .5, .8]); L = L/np.linalg.norm(L)
for i, (el, az, ttl) in enumerate(((22, 40, 'From the front'), (6, 0, 'From the side'))):
    ax = fig.add_subplot(1, 2, i+1, projection='3d', proj_type='ortho')
    P, C = [], []
    for m, c in ((hat, (.95, .78, .1)), (insert, (.45, .85, .35)), (back, (.8, .3, .25)), (front, (.25, .5, .85))):
        g = m.to_mesh(); q = g.vert_properties[:, :3][g.tri_verts]; n = np.cross(q[:, 1]-q[:, 0], q[:, 2]-q[:, 0]); n /= np.linalg.norm(n, axis=1)[:, None]+1e-12
        s = .55+.45*np.clip(n@L, 0, 1); P.append(q); C.append(np.clip(np.array(c)[None]*s[:, None], 0, 1))
    ax.add_collection3d(Poly3DCollection(np.concatenate(P), facecolors=np.concatenate(C), edgecolors='none'))
    ax.set_xlim(-70, 70); ax.set_ylim(-75, 65); ax.set_zlim(-72, 68); ax.set_box_aspect((1, 1, 1), zoom=1.5); ax.view_init(el, az); ax.set_axis_off(); ax.set_title(ttl)
plt.tight_layout(); plt.savefig(os.path.join(OUT, 'cable-ring.png'), dpi=80)
