"""Movement reel. Reuse the project's set and wardrobe, with new choreography."""
from pathlib import Path
import runpy
from math import pi, sin

from engine.animation import glance, motion
from engine.camera import Shot
from engine.core import V, ease, lerp
from engine.scene import Scene

buz = runpy.run_path(str(Path(__file__).resolve().parents[2]/"stories/buz/scene.py"))
old, kid, a, b = [buz[k] for k in ("old", "kid", "a", "b")]
detail, hole = buz["detail"], buz["hole"]

def animate(m,t):
    buz["ambient"](m,t)
    if t < 2:
        motion.walk(m,t,a,V(0,0,-5.4),stride=.76,cadence=2.25,turn=glance(t,.23,.7),wave=.6*ease(.6,1.3,t))
    elif t < 4:
        motion.run(m,t-2,b,V(0,0,-6.3),expression="determined")
    elif t < 5.5:
        motion.react(m,t-4,a,V(0,0,-7),angry=t>4.65,both=True)
    elif t < 7.5:
        s=t-5.5
        hole(m,t,0,0,ease(0,.38,s),1.12*ease(.32,1,s),s-.95)
        motion.swim(m,t,kid,0,0,s-.62,sc=.735,detail=detail)
    elif t < 10.5:
        s=t-7.5
        hands,h,H=motion.crawl(m,s,old,V(0,0,-5.2),lower=1.05,speed=.63,
                                wide=ease(2.2,2.95,s),detail=detail)
        motion.rope(m,hands[1],V(.8,.06,-7),material=80)
        m.air.breath(h,H,t)
    elif t < 13.5:
        s=t-10.5
        hole(m,t,0,0,1,1.12,2)
        r=ease(0,.93,s)
        u=ease(1.02,2.94,s)
        p=V(-.36,0,-3.54-.94*u)
        hands,h,H=motion.prone(m,t,old,p,reach=.2+.8*r-.49*u,detail=detail,look=.18)
        grip=lerp(V(.08,.19,-.44),V(.10,.2,-2.52),u)
        if s<1.02:
            motion.swim(m,t,kid,.37,0,3,sc=.735,yaw=pi-.61,detail=detail,hold=grip)
        else:
            motion.pull(m,t,kid,V(.37,0,0),V(.51,0,-2.22),grip,u,.735,detail=detail)
        motion.rope(m,hands[1],grip,material=80,sag=.35*(1-r)+.034)
    else:
        s=t-13.5
        motion.roll_sideways(m,s,old,V(0,0,-2.6),pi/2,duration=2.5,turns=1,detail=detail,
                             mood="squint" if s<2.25 else "smile")

def shot(name,start,end,p,q,r,s,fov):
    return Shot(name,start,[(start,p,q,fov),(end,r,s,fov)],light="dawn",rim=1.09,rocking=name in ("fall","pull","roll"))

shots=[
 shot("walk",0,2,(1,2.1,.82),(0,1.66,-5.4),(.35,1.91,4.25),(0,1.66,-1.98),49),
 shot("run",2,4,(-1.7,1.01,-.49),(0,1.74,-6.3),(1.4,1.85,4.82),(0,1.74,-.99),51),
 shot("react",4,5.5,(-.41,2.36,-2.94),(0,2.32,-6.8),(.3,2.36,-3.54),(0,2.36,-6.8),51),
 shot("fall",5.5,7.5,(1.3,2.7,4.26),(0,1.42,0),(-.33,1.77,3.32),(0,.14,0),54),
 shot("crawl",7.5,10.5,(4.85,1.92,-1.04),(0,1.23,-4.32),(.42,1.33,.36),(0,.55,-2.48),66),
 Shot("pull",10.5,[
   (10.5,(5.21,2.3,-.39),(0,.39,-.96),68),
   (11.78,(4.62,3.15,-.35),(0,.31,-.86),68),
   (13.5,(3.65,3.68,-1.59),(0,.35,-2.48),66)
 ],light="dawn",rim=1.09),
 shot("roll",13.5,16,(4.59,3.1,-2.38),(.38,.42,-2.61),(4.9,3.07,-5.69),(.38,.42,-5.96),57)
]
scene=Scene(16,shots,buz["world"],animate,cast=(old,kid,a,b),shader=buz["scene"].shader)
titles=["Yürüyüş","Koşu","Tepki","Suya düşüş","Sürünme","İple çekme","Yuvarlanma"]
