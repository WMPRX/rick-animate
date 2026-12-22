from pathlib import Path
from math import sin,cos,pi
import numpy as np
from engine.scene import Scene
from engine.camera import Shot
from engine.core import V,up,rot,tilt,roll,eye3,ease,lerp,sat,unit,align
from engine.characters import CharacterSpec as C
from engine.animation import motion, glance
from functools import partial
from engine.environments import pine,bank,house,lantern
P=Path(__file__).parent
kid=C('Efe','knit','#fff2df','#ed273d','#ffe0af',hat='#e2243a',ratio=1.08,band=(1.03,1.13))
old=C('Hasan','knit','#ffdfb9','#ffa812','#253854',hat='#183453')
a=C('Cem','swept','#ffe9d8','#008f9c','#ffd467',hair='#392336')
b=C('Ali','knit','#ffce9b','#803fb8','#e7c2fb',hat='#57348f')
c=C('Ece','knit','#ffede1','#cb5069','#fff0ba',hat='#327177')
d=C('Can','swept','#fac597','#335491','#ffa241',hair='#703232')
cast=(kid,old,a,b,c,d)
def world(m):
    m.box(V(0,-.155,0),(155,.31,155),40)
    rng=np.random.default_rng(5)
    for i in range(38):
        ang=i*2*pi/38
        pos=V(42*sin(ang),-3,42*cos(ang))
        h=rng.uniform(8,20)
        m.shape(pos,[13,6,2,.1],[0,h*.49,h*.86,h],21,n=8)
    for j in range(40):
        ang=j*2*pi/40
        x,z=18*sin(ang),18*cos(ang)-1
        bank(m,V(x,-.3,z),(4,1.25+sin(ang*6)*.35,3.6))
        if j not in [17,18,19,22,23,24]:pine(m,V(x,0,z),rng.uniform(3,9),phase=j)
    for x,z in [(-5.5,-18),(6.5,-18),(-11,-15),(12,-15)]:
        house(m,V(x,.42,z),w=4.8,h=3.75,c=.7)
    for i in range(16):
        x=(i-8)*1.65
        bank(m,V(x,-.18,-14.75+sin(i*3)*.48),(2,.61+.16*cos(i),1.9))
    for x in [-4,4]:
        m.rod(V(x,0,-12.8),V(x,3.8,-12.8),.07,44)
        m.rod(V(x,3.76,-12.8),V(x,3.76,-12.12),.056,44)
        lantern(m,V(x,3.34,-12.2))
def detail(m,s,h,H):
    if s==old:
        for i in [-1,1]:
            m.ball(h+H@V(i*.124,-.159,.423),(.152,.07,.082),82,R=H@roll(-i*.23))
            m.ball(h+H@V(i*.424,.036,.095),(.063,.147,.138),82,R=H)
        m.ball(h+H@V(0,-.356,.206),(.267,.147,.146),82,R=H)
        m.ball(h+H@V(0,-.081,.475),(.062,.053,.058),14,R=H)
    if s==kid:m.ball(h+H@V(0,.592,0),.108,82)
stand = partial(motion.stand, detail=detail)
swim = partial(motion.swim, detail=detail)
prone = partial(motion.prone, detail=detail)
pull = partial(motion.pull, detail=detail)

def hole(m,t,x,z,crack,radius,age):
    m.uniforms['fracture']=(x,z,crack,radius)
    if radius<.08:return
    for i in range(18):
        u=i*2*pi/18
        l=radius*(1+.082*cos(7*u)+.05*sin(13*u)+.037*sin(17*u))
        jump=.64*max(0,1-((age-.062)/.423)**2)
        f=V(cos(u),0,sin(u))
        center=V(x,.012+.032*sin(i+4*t),z)+f*(l*.934+.14*sin(i*33)+jump*.5)
        m.box(center+up*(jump*.46),(.18+.112*cos(i*31),.09,.29+.16*cos(i*3)),81,R=rot(-u)@roll(.14+.3*cos(i)+jump*4))
    if 0<age<1.15:
        for i in range(54):
            angle=i*2.399
            q=age*(1.02+.28*cos(i*45))
            y=q*(6+1.85*sin(i*11)-8.6*q)
            if y>0:
                pos=V(x,y,z)+V(cos(angle),0,sin(angle))*(.46*radius+q*(1.9+.8*sin(i)))
                r=.044+.031*cos(i*4)
                m.ball(pos,(r,2*r,r),81,R=rot(-angle)@roll(-q),n=7,m=5)
        m.air.powder(V(x,.22,z),age,1.6)
def ambient(m,t):
    m.air.snow(m.eye,t,570,13)
    m.uniforms.update(fracture=(0,0,0,0),pressure=(0,0,0))
def plunge(m,t):
    ambient(m,t)
    hole(m,t,0,0,ease(33.48,35.89,t),1.67*ease(36.15,36.96,t),t-36.95)
    for i,s in [(-1,a),(1,b)]:
        phase=t-36.58-.113*i
        if t<35.62:
            motion.run(m,t-35.62,s,V(i*.687,0,-.09*i),expression='determined' if t<34 else 'surprised')
        else:swim(m,t,s,i*.687,.06*i,phase,turn=-.14*i)
shots=[]
def shot(name,start,end,first,last,*extra,light='dawn',sd=.16):
    if name in "gol kiyi halat kollar cek agirlik dagil alan".split():sd=.177
    shots.append(Shot(name,start,[(start,*first),*extra,(end,*last)],light=light,sd=sd,rim=1.09,rocking=name in "su usuyor yarilma mesafe kenar el uzat cek".split()))
shot('adim',31,32.88,((1.55,1.54,-6.3),(0,1.65,-12.1),52,3),((-.4,.5,-2.9),(0,.64,-7.33),52,-3))
shot('catlak',32.88,35.6,((-1.19,.68,-4.42),(-.42,.4,-7.07),50,-3),((.04,2.88,2.47),(0,.14,0),65,4))
shot('yarilma',35.6,38.56,((.06,6.9,4.48),(0,1.13,0),53,5),((1.15,1.84,5.05),(0,.05,0),57,-2),(36.59,(1.87,4.87,5.1),(0,1.42,0),54,0))
exec((P/'actors.py').read_text())
shot('gol',0,1.84,((2.8,5.2,7.4),(0,1.18,0),52,-5),((.32,1.65,3.5),(0,1.37,0),55,1))
shot('ilk',1.84,3.52,((-.76,.39,1.46),(0,.24,0),50),((.13,3.4,1.8),(0,.2,0),52,5))
shot('korku',3.52,4.64,((.6,2.85,2.33),(0,2,.18),41),((.07,2.58,1.7),(0,2.04,.22),46,-4))
shot('su',4.64,6.56,((1.15,2.1,4.42),(0,1.16,0),56,-2),((-.59,.91,2.55),(0,.2,0),49,2),(5.42,(.79,3.13,3.87),(0,.06,0),55))
shot('kiyi',6.56,9.44,((-2.35,2.95,-1.6),(0,1.46,-12),53),((.38,1.98,-6.18),(0,1.9,-11.8),55,-2))
shot('ihtiyar',9.44,11.18,((-.84,1.52,-6.31),(0,1.91,-10.87),48),((0,2.41,-8.39),(0,2.24,-10.78),48))
shot('karar',11.18,13.12,((.28,2.59,-8.71),(0,2.21,-10.68),48),((-.22,2.26,-8.71),(0,2.14,-10.66),51,-3))
shot('canta',13.12,14.48,((2.72,1.28,-6.92),(.28,1.49,-10.47),55),((1.89,2.4,-7.64),(.52,.85,-10.31),54))
shot('halat',14.48,16.64,((1.48,1.78,-8.89),(.78,.66,-10.26),54,-4),((.76,2.16,-8.19),(.66,1.57,-10.28),46,1))
shot('yatis',16.64,18.72,((3.22,2.3,-6.55),(0,1.28,-10.03),53),((5.61,1.55,-6.62),(0,.64,-9.94),64))
shot('emekle',18.72,21.12,((.75,.98,-5.5),(0,.55,-8.42),54),((-.16,.77,-4.76),(0,.48,-6.68),55,-2))
shot('itiraz',21.12,23.28,((2.35,1.04,-3.71),(0,1.9,-11.8),54,-3),((1.47,2.18,-6.54),(0,2.16,-11.7),54,2))
shot('bagiris',23.28,24.16,((.22,2.4,-8.56),(.67,2.72,-11.46),47),((.85,2.84,-9.21),(.67,2.71,-11.4),49))
shot('usuyor',24.16,25.28,((.59,.73,2.54),(0,.31,0),48),((-.04,.57,1.98),(0,.32,0),48))
shot('itiraz2',25.28,27.48,((-.34,3.07,-8.69),(-.72,2.66,-11.56),51),((-1.28,2.45,-9.36),(-.72,2.72,-11.53),51,-3))
shot('rakip',27.48,28.68,((0,1.54,-5.91),(0,1.85,-11.6),56),((-.52,2.09,-6.57),(0,1.89,-11.6),58))
shot('kosu',28.68,31,((.41,1.35,-6.18),(0,1.77,-12.1),54),((1.24,2.21,-1.07),(0,1.75,-6.54),54,-2))
exec((P/"second.py").read_text())
shots.sort(key=lambda i:i.start)
def animate(m,t):
    t+=.00001
    for boundary in (4.64,6.56,9.44,16.64,21.12,24.16,25.28,28.68,38.56,49.28,57.44,61.68,74.56,80.8,85.92):
        if round(t*30)==round(boundary*30): t=max(t,boundary)
    if m.shot=="ihtiyar" and t<9.44:t=9.44
    if m.shot=="usuyor" and t<24.16:t=24.16
    if m.shot=="sakin" and t<38.56:t=38.56
    if m.shot=="kosu" and t<28.68:t=28.68
    if t<31:intro(m,t)
    elif t<38.56:plunge(m,t)
    elif t<66:rescue(m,t)
    else:ending(m,t)
exec((P/"audio.py").read_text())
scene=Scene(length=92,cues=cues,shots=shots,world=world,animate=animate,cast=cast,shader=(P/'ice.glsl').read_text())
