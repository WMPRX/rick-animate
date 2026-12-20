"""Kayıp anahtar. Four cuts using the same key, two grip rigs and a reaction wave."""
from math import cos, pi, sin
from pathlib import Path
import runpy
from engine.animation.performance import present, reveal, shovel
from engine.camera import Shot
from engine.core import V, ease, tilt
from engine.scene import Scene

from engine.environments import pine, bank


def world(m):
    m.box(V(0,-.15,0),(160,.3,160),40)
    for i in range(26):
        x = (i%13-6)*2.3
        z = -6 - 5*(i//13) + 1.1*sin(i*2)
        pine(m,V(x,0,z),6+2*cos(i*3),i)
        bank(m,V(x,.05,z),(2.3,.68,1.4))

cast = runpy.run_path(str(Path(__file__).resolve().parents[2]/"stories/buz/scene.py"))
worker, l, r, back = (cast[k] for k in ("old","a","b","c"))

def key(m, p, A):
    def pt(x,y):
        return p+A@V(x,y,0)
    arc = [pt(-.32+.17*cos(i*pi/10),.17*sin(i*pi/10)) for i in range(21)]
    for a,b in zip(arc,arc[1:]):
        m.rod(a,b,.048,14)
    m.box(pt(.16,0),(.67,.092,.09),14,R=A)
    for x in (.26,.43):
        m.box(pt(x,-.08),(.096,.16,.09),14,R=A)

def animate(m,t):
    if t < 2:
        shovel(m,t,worker,V(0,0,0),period=2,detail=cast["detail"])
        for j in range(14):
            s = ease(.88,1.78,t-.007*j)
            a = j*2.4
            q = V(.27+.31*cos(a)+s*(1.55+.36*sin(j)),.1+(1+.16*j)*s*(1-s),1.55+.19*sin(a)+.23*s)
            m.ball(q,.15+.05*cos(j),24)
        key(m,V(.28,.071,1.52),tilt(-pi/2))
        sparkle = ease(1.49,1.63,t)-ease(1.63,1.82,t)
        if sparkle > 0:
            for ang in (0,pi/2,pi/4,-pi/4):
                offset = V(cos(ang),0,sin(ang)) * sparkle * (.126 if ang in (0,pi/2) else .075)
                center = V(-.04,.128,1.35)
                m.rod(center-offset,center+offset,.011*sparkle,46)
    elif t < 4.1:
        _, center, A = present(m,t-2,worker,V(0,0,0),detail=cast["detail"])
        key(m,center,A)
    else:
        for actor,x,z,dt,side in [(back,0,-1.7,.52,1),(l,-.79,0,.14,1),(r,.79,.14,.33,-1)]:
            reveal(m,t-4.1,actor,V(x,0,z),yaw=-.17*x,delay=dt,side=side)

def shot(name,t,end,eye,aim,last,fov):
    return Shot(name,t,[(t,eye,aim,fov),(end,last,aim,fov)],light="dawn",rim=1.1,shadow=((0,0,0),8))

shots=[
    shot("push",0,1,(3,2.58,5.3),(0,1.59,.58),(2.27,2.34,5.04),50),
    shot("snow",1,2,(.61,2.55,2.28),(.28,.05,1.52),(.34,2.24,2.07),56),
    shot("show",2,3,(.28,2.4,4.9),(0,2.06,.15),(.12,2.46,4.21),43),
    shot("clue",3,4.1,(.08,2.19,2.95),(0,2.04,.75),(0,2.04,2.69),56),
    shot("reaction",4.1,6,(.42,2.45,6.73),(0,2.34,0),(-.13,2.53,6.35),54),
]
scene=Scene(6,shots,world,animate,cast=(worker,l,r,back),shader="""
void deform(inout vec3 p,inout vec3 n){}
void paint(inout vec3 col,int k,vec3 p,vec3 n,float nl,float a,float grit){
    if(k==82) col=vec3(.96,1.01,1.12)*(.85+.17*nl);
}
""")
caption_starts = (0, 1, 2.36, 3, 4.1)
titles=["Karı kazdı.", "Bir şey parladı.", "Yoksa bu…", "Kayıp anahtar!", "Herkes şaşırdı."]
