"""Camera arm + post on the Y1 front plate's four BF12 M5 holes (46 x 18).
Run: python camera_mount.py <output folder>. Needs manifold3d, numpy, matplotlib."""
import math, os, struct, sys, itertools
import numpy as np
from manifold3d import Manifold as M, CrossSection as CS
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
N=64
# X right, Y forward off the plate, Z up; origin = midway between the top two M8 beam bolts
HZ=-131.; COLS=(-23.,23.); ROWS=(HZ-9,HZ+9)
AX,AY=25.,140.; T=10.; ZB,ZT=HZ-18,HZ+18; BT=ZB+16; C=42.; RIM=2.8; BZ=BT+C
SHOE=105.                       # nearest dust shoe, X all the way left
HW,BACK,FRONT,DN=34.,28.,65.,12.; UP=70.   # camera body about the ball; UP is generous
def b(x0,x1,y0,y1,z0,z1): return M.cube([x1-x0,y1-y0,z1-z0]).translate([x0,y0,z0])
def cz(d,h): return M.cylinder(h,d/2,d/2,N)
plan=CS([[(-10,0),(10,0),(10,T),(AX+9,AY),(AX-9,AY),(-10,T)]])
side=M.extrude(CS([[(0,ZB),(AY,ZB),(AY,BT),(62,BT),(T,ZT),(0,ZT)]]),200).rotate([90,0,90]).translate([-100,0,0])
arm=(M.extrude(plan,36).translate([0,0,ZB])^side)+b(-33,33,0,T,ZB,ZT)+cz(30,16).translate([AX,AY,ZB])
for x in COLS:
    for z in ROWS: arm-=cz(5.5,40).rotate([-90,0,0]).translate([x,-5,z])
arm-=cz(5.5,60).translate([AX,AY,ZB-20])
for y in(70,105): arm-=b(-20,80,y,y+6,ZB+6.5,ZB+9.5)
post=cz(30,3)+M.cylinder(4,15,11,N).translate([0,0,3])+cz(22,C+RIM)
post-=M.sphere(6.7,128).translate([0,0,C])
k=C-28
post-=M.extrude(CS([[(-5,k+6),(5,k+6),(5,k+17),(1,k+21),(1,k+60),(-1,k+60),(-1,k+21),(-5,k+17)]]),60).rotate([90,0,0]).translate([0,30,0])
post-=M.batch_hull([cz(9.2,24).rotate([-90,0,0]),cz(9.2,24).rotate([-90-27,0,0])]).translate([0,0,C])+b(-4.6,4.6,0,20,C,C+20)
s=k+14
post-=cz(3.4,40).rotate([0,90,0]).translate([-20,0,s])
post-=cz(6.6,10).rotate([0,90,0]).translate([8.3,0,s])
post-=M.cylinder(10,5.8/math.sqrt(3),5.8/math.sqrt(3),6).rotate([0,-90,0]).translate([-8.3,0,s])
post-=cz(5.5,17).translate([0,0,-1])+b(-4.2,4.2,-20,4.2,8,12.6)
for n,p in(("arm",arm),("post",post)): print(n,p.status(),"pieces",len(p.decompose()),round(p.volume()/1000,1),"cm3")
# local +y is where the camera looks; aim = degrees right of straight back
def turn(p,aim): return p.rotate([0,0,180+aim])
def cam(down,aim):
    c=b(-HW,HW,BACK,FRONT,-DN,UP)+cz(8.31,30).rotate([-90,0,0])+M.sphere(6.64,N)
    return turn(c.rotate([-down,0,0]),aim).translate([AX,AY,BZ])
def pst(aim): return turn(post,aim).translate([AX,AY,BT])
c=tuple(turn(b(-1,1,45,47,0,1),30).translate([AX,AY,0]).to_mesh().vert_properties.mean(0)); print('aim 30 glass side at x,y',c[:2])
plate=b(-50,90,-9,0,-280,16)
for aim in(0,15,30):
    pp=pst(aim)+arm+plate
    ok=[d for d in range(-10,60,2) if (cam(d,aim)^pp).volume()<.1]
    print("aim",aim,"clear tilt down",(min(ok),max(ok)),"gap-free",len(ok)==(max(ok)-min(ok))//2+1)
P=np.array(list(itertools.product((-HW,HW),(BACK,FRONT),(-DN,UP))),float)
for aim in(0,15,30,45,60):
    a=math.radians(aim); r=[]
    for d in(0,10,20,30):
        q=math.radians(d); f=P[:,1]*math.cos(q)+P[:,2]*math.sin(q)
        r.append((d,round(SHOE-(AX+f*math.sin(a)+P[:,0]*math.cos(a)).max())))
    print("aim",aim,"gap at X limit by tilt",r)
print("overlap",round((pst(30)^arm).volume(),3),"ball z",BZ,"body bottom",BZ-DN,"arm top",BT,"underside",ZB)
def tris(p):
    m=p.to_mesh(); V=np.array(m.vert_properties)[:,:3]; return V[np.array(m.tri_verts)]
def nor(t):
    n=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]); return n/np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-12)
def save(p,name):
    q=p.bounding_box(); p=p.translate([-q[0],-q[1],-q[2]]); t=tris(p); n=nor(t)
    with open(os.path.join(sys.argv[1],name),"wb") as f:
        f.write(name.encode().ljust(80)); f.write(struct.pack("<I",len(t)))
        for a,v in zip(n,t): f.write(struct.pack("<12fH",*a,*v.ravel(),0))
    print(name,[round(v,1) for v in p.bounding_box()[3:]])
save(arm,"camera-arm.stl"); save(post,"camera-post.stl")
fig=plt.figure(figsize=(15,7)); L=np.array([.3,.5,.8])
for i,(el,az) in enumerate(((22,50),(10,0))):
    a=fig.add_subplot(1,2,i+1,projection="3d")
    for p,c in((arm,(1,.8,.1)),(pst(20),(1,.5,.1)),(cam(8,20),(.35,.35,.4))):
        t=tris(p); sh=.35+.65*np.clip(nor(t)@L,0,1); a.add_collection3d(Poly3DCollection(t,facecolors=np.clip(sh[:,None]*np.array(c),0,1)))
    a.set_xlim(-60,120);a.set_ylim(-10,170);a.set_zlim(-170,10);a.view_init(el,az);a.set_box_aspect((1,1,1)); a.set_xlabel("right");a.set_ylabel("forward")
plt.tight_layout(); plt.savefig(os.path.join(os.path.dirname(os.path.abspath(__file__)),"camera-mount.png"),dpi=75)
