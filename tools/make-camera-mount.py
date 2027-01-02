"""Camera arm, post and socket test piece. The camera's ball stem comes out of its BOTTOM edge, so it
stands upright in the socket. Arm bolts to the upper two of the Y1 front plate's BF12 M5 holes, 46 apart.
Run: python make-camera-mount.py <output folder>. Needs manifold3d, numpy, matplotlib."""
import math, os, struct, sys, itertools
import numpy as np
from manifold3d import Manifold as M, CrossSection as CS
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
N=64
# X right, Y forward off the plate, Z up; origin = midway between the top two M8 beam bolts.
# That frame is LEFT-HANDED, so the arm and the picture are mirrored on the way out (flip).
def flip(p): return p.mirror([1,0,0])
HZ=-131.; COLS=(-23.,23.); ROWS=(HZ-9,HZ+9)
AX,AY=50.,140.; T=10.; ZB,ZT=-172.,HZ+18; BT=ZB+16; C=36.; RIM=2.8; BZ=BT+C
SHOE=105.                                   # nearest dust shoe, X all the way left
BALL,STEM,LEN=13.28,8.31,28.                # LEN = ball centre to the camera's bottom edge
HW,DEEP,TALL=34.,25.,70.                    # half width, stem to the farther face, body height (generous)
NUB_R,NUB=3.9,8.9                           # nub past the ball, read off a photo: about 1.8 long
PLUG=15.                                    # stem to plug, off the same photo
def b(x0,x1,y0,y1,z0,z1): return M.cube([x1-x0,y1-y0,z1-z0]).translate([x0,y0,z0])
def cz(d,h,n=N): return M.cylinder(h,d/2,d/2,n)
def socket(body,c):
    k=c-28; s=c-14
    body-=M.sphere(6.7,128).translate([0,0,c])
    # room under the ball for the nub, at any tilt the rim allows
    body-=(M.sphere(9.6,96)^M.cylinder(12,12*math.tan(math.radians(55)),0,96).translate([0,0,-12])).translate([0,0,c])
    body-=M.extrude(CS([[(-5,k+6),(5,k+6),(5,k+17),(1,k+21),(1,k+60),(-1,k+60),(-1,k+21),(-5,k+17)]]),60).rotate([90,0,0]).translate([0,30,0])
    body-=cz(3.4,40).rotate([0,90,0]).translate([-20,0,s])
    body-=cz(6.6,10).rotate([0,90,0]).translate([8.3,0,s])
    return body-M.cylinder(10,5.8/math.sqrt(3),5.8/math.sqrt(3),6).rotate([0,-90,0]).translate([-8.3,0,s])
test=socket(b(-15,15,-15,15,0,4)+cz(22,28+RIM,128),28.)
post=socket(cz(30,3,128)+M.cylinder(4,15,11,128).translate([0,0,3])+cz(22,C+RIM,128),C)
post-=cz(5.5,16).translate([0,0,-1])+b(-4.2,4.2,-20,4.2,7,11.6)
# a 10 x 16 strip, and an upright that widens at 45 degrees to the two upper holes: no supports
L0=math.hypot(AX,AY-5); ang=math.degrees(math.atan2(AY-5,AX))
strip=b(0,L0,-5,5,ZB,ZB+16).rotate([0,0,ang]).translate([0,5,0])^b(-100,200,0,300,-300,0)
up=M.extrude(CS([[(-10,ZB),(10,ZB),(10,HZ-17),(31,HZ+4),(31,ZT),(-31,ZT),(-31,HZ+4),(-10,HZ-17)]]),T).rotate([90,0,0]).translate([0,T,0])
gus=M.extrude(CS([[(0,ZB),(45,ZB),(45,BT),(12,HZ),(0,HZ)]]),10).rotate([90,0,0]).translate([0,5,0]).rotate([0,0,ang]).translate([0,5,0])^b(-100,200,0,300,-300,0)
arm=strip+up+gus+cz(30,16).translate([AX,AY,ZB])
for x in COLS: arm-=cz(5.5,40).rotate([-90,0,0]).translate([x,-5,ROWS[1]])
arm-=cz(5.5,60).translate([AX,AY,ZB-20])
for n,p in(("arm",arm),("post",post),("test",test)): print(n,p.status(),"pieces",len(p.decompose()),round(p.volume()/1000,1),"cm3")
def cam(down,aim,wire=True):       # local: looks toward -y (the machine)
    c=b(-HW,HW,-DEEP,12,LEN,LEN+TALL)+cz(STEM,LEN+1)+M.sphere(BALL/2,N)+cz(2*3.75,NUB-1).translate([0,0,-(NUB-.4)])
    if wire: c+=cz(8.5,LEN-5).translate([PLUG,0,5.5])+cz(5,20).translate([PLUG,0,-14])
    return c.rotate([down,0,0]).rotate([0,0,aim]).translate([AX,AY,BZ])
P0=post.translate([AX,AY,BT]); plate=b(-50,95,-9,0,-280,16)
for aim in(0,20,40):
    ok=[d for d in range(-34,36,2) if (cam(d,aim)^(P0+arm+plate)).volume()<.1]
    print("aim",aim,"clear tilt",(min(ok),max(ok)) if ok else None,"gap-free",bool(ok) and len(ok)==(max(ok)-min(ok))//2+1)
P=np.array(list(itertools.product((-HW,HW),(-DEEP,12),(LEN,LEN+TALL))),float)
def far(d,aim):
    q=math.radians(d); a=math.radians(aim); f=-P[:,1]*math.cos(q)+P[:,2]*math.sin(q)
    return (AX+f*math.sin(a)+P[:,0]*math.cos(a)).max()
for aim in(0,15,30,45): print("aim",aim,"gap at X limit, tilt 0/10/20/28",[round(SHOE-far(d,aim)) for d in(0,10,20,28)])
print("worst over every direction, tilt 0/10/20/28",[round(SHOE-max(far(d,a) for a in range(0,360,3))) for d in(0,10,20,28)])
print("ball z",BZ,"body bottom",BZ+LEN,"lens about",BZ+LEN+28,"arm underside",ZB,"overlap",round((P0^arm).volume(),3))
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
save(test,"camera-socket-test.stl"); save(flip(arm),"camera-arm.stl"); save(post,"camera-post.stl")
# RIGHT SIDE. The tablet pole stands in front of the outboard holes, so this one takes only the inboard
# column. Here X is measured from that column TOWARD THE BED (a right-handed frame, no flip). The fin's
# edge is 70 from the upper hole, his measurement; it leans, so about 51 at the lens.
RX,RY=40.,70.; RSHOE=95.        # shoe or hose to the upper hole, X all the way right: measured
rarm=M.extrude(CS([[(20,ZB),(RX+12,ZB),(RX+12,-150),(RX-25,ZT),(-10,ZT),(-10,-142)]]),T).rotate([90,0,0]).translate([0,T,0])
rarm+=b(RX-5,RX+5,0,RY,ZB,ZB+16)+cz(30,16).translate([RX,RY,ZB])
rarm+=M.extrude(CS([[(0,ZB),(40,ZB),(40,BT),(T,-142),(0,-142)]]),10).rotate([90,0,90]).translate([RX-5,0,0])
for z in ROWS: rarm-=cz(5.5,40).rotate([-90,0,0]).translate([0,-5,z])
rarm-=cz(5.5,60).translate([RX,RY,ZB-20])
mv=[RX-AX,RY-AY,0]; fin=M.extrude(CS([[(-60,-300),(70+(HZ+9+300)*.325,-300),(70-(HZ+9)*-.325-16*.325,16),(-60,16)]]),9).rotate([90,0,0])
def rcam(d,aim): return cam(d,-aim,False).translate(mv)      # aim: positive = toward the bed
for aim in(0,20,40):
    ok=[d for d in range(-34,36,2) if (rcam(d,-aim)^(P0.translate(mv)+rarm+fin)).volume()<.1]
    print("right, aim",aim,"clear tilt",(min(ok),max(ok)),"outboard edge",round(rcam(0,-aim).bounding_box()[0]))
    print("   gap to the shoe, tilt 0/10/20",[round(RSHOE-rcam(d,-aim).bounding_box()[3]) for d in(0,10,20)])
print("right arm",rarm.status(),"pieces",len(rarm.decompose()),round(rarm.volume()/1000,1),"cm3"); save(rarm,"camera-arm-right.stl")
fig=plt.figure(figsize=(15,7)); L=np.array([.3,.5,.8])
def draw(a,parts):
    for p,c in parts:
        t=tris(p); sh=.35+.65*np.clip(nor(t)@L,0,1); a.add_collection3d(Poly3DCollection(t,facecolors=np.clip(sh[:,None]*np.array(c),0,1)))
a=fig.add_subplot(1,2,1,projection="3d"); draw(a,tuple((flip(p),c) for p,c in((arm,(1,.8,.1)),(P0,(1,.5,.1)),(cam(10,20),(.35,.35,.4)),(b(-51,51,-9,0,-180,16),(.7,.7,.75)))))
a.set_xlim(-120,60);a.set_ylim(-10,170);a.set_zlim(-180,0);a.view_init(25,60);a.set_box_aspect((1,1,1)); a.set_xlabel("minus = right, toward the bed");a.set_ylabel("forward")
a=fig.add_subplot(1,2,2,projection="3d"); draw(a,((fin,(.7,.7,.75)),(rarm,(1,.8,.1)),(P0.translate(mv),(1,.5,.1)),(rcam(5,-20),(.35,.35,.4)),(cz(38,290).translate([-34,45,-280]),(.2,.2,.2))))
a.set_xlim(-60,120);a.set_ylim(-10,170);a.set_zlim(-180,0);a.view_init(25,60);a.set_box_aspect((1,1,1)); a.set_xlabel("toward the bed")
plt.tight_layout(); plt.savefig(os.path.join(os.path.dirname(os.path.abspath(__file__)),"camera-mount.png"),dpi=75)
# would the earlier socket have taken the nub?
old=cz(22,30.8,128)-M.sphere(6.7,128).translate([0,0,28])
old-=M.extrude(CS([[(-5,6),(5,6),(5,17),(1,21),(1,60),(-1,60),(-1,21),(-5,17)]]),60).rotate([90,0,0]).translate([0,30,0])
print("nub overlap, old socket",round((old^cz(7.5,NUB-1).translate([0,0,28-(NUB-.4)])).volume(),1),"new",round((test^cz(7.5,NUB-1).translate([0,0,28-(NUB-.4)])).volume(),1),"mm3")
