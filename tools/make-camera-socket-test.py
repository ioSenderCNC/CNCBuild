import math, os, struct, sys
import numpy as np
from manifold3d import Manifold as M, CrossSection as CS
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
N=128
BALL=13.28; STEM=8.31; CAV=13.40; OD=22.0; C=28.0; RIM=2.8; SCREW_Z=14.0
def cyl(d,h): return M.cylinder(h,d/2,d/2,N)
def box(x,y,z): return M.cube([x,y,z],False).translate([-x/2,-y/2,0])
foot=box(30,30,4)
body=foot+cyl(OD,C+RIM)
body-=M.sphere(CAV/2,N).translate([0,0,C])
# slot: wide at the flexing neck, 45 degree roof, narrow slit beside the ball
prof=CS([[(-5,6),(5,6),(5,17),(1,21),(1,40),(-1,40),(-1,21),(-5,17)]])
slot=M.extrude(prof,60).rotate([90,0,0]).translate([0,30,0])
body-=slot
# notch on +y so the stem can lie right over
body-=M.batch_hull([cyl(9.2,24).rotate([-90,0,0]),cyl(9.2,24).rotate([-117,0,0])]).translate([0,0,C])+box(9.2,20,20).translate([0,10,C])
# M3 clamp screw along x
body-=cyl(3.4,40).rotate([0,90,0]).translate([-20,0,SCREW_Z])
body-=cyl(6.6,10).rotate([0,90,0]).translate([8.3,0,SCREW_Z])
body-=M.cylinder(10,5.8/math.sqrt(3),5.8/math.sqrt(3),6).rotate([0,-90,0]).translate([-8.3,0,SCREW_Z])
print("status",body.status(),"pieces",len(body.decompose()),"volume",round(body.volume()/1000,2),"cm3",body.bounding_box())
# fit check: real ball and stem, tilted
ball=M.sphere(BALL/2,N); stem=cyl(STEM,40)
def hit(ax,t):
    s=(ball+stem).rotate([-t,0,0] if ax=="+y" else [t,0,0] if ax=="-y" else [0,t,0])
    return (s.translate([0,0,C])^body).volume()
for ax in("+y","-y","x"):
    ok=[t for t in range(0,130) if hit(ax,t)<0.02]
    print(ax,"clear tilt up to",max(ok) if ok else None,"contiguous",ok==list(range(len(ok))))
for dz in (0,1,2,3): print("pull out",dz,round((ball.translate([0,0,C+dz])^body).volume(),2))
m=body.to_mesh(); V=np.array(m.vert_properties)[:,:3]; F=np.array(m.tri_verts)
T=V[F]; n=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); n/=np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-12)
out=sys.argv[1]; os.makedirs(out,exist_ok=True)
with open(os.path.join(out,"camera-socket-test.stl"),"wb") as f:
    f.write(b"camera socket test".ljust(80)); f.write(struct.pack("<I",len(T)))
    for a,b in zip(n,T): f.write(struct.pack("<12fH",*a,*b.ravel(),0))
fig=plt.figure(figsize=(11,6))
for i,(el,az) in enumerate(((30,50),(20,-60))):
    a=fig.add_subplot(1,2,i+1,projection="3d"); sh=.35+.6*np.clip(n@np.array([.4,.3,.85]),0,1)
    a.add_collection3d(Poly3DCollection(T,facecolors=np.c_[sh,sh*.8,sh*.15]))
    a.set_xlim(-16,16);a.set_ylim(-16,16);a.set_zlim(0,32);a.view_init(el,az);a.set_box_aspect((1,1,1))
plt.savefig(os.path.join(os.path.dirname(os.path.abspath(__file__)),"socket.png"),dpi=80)
