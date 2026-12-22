def cord(m,pts,r=.046,k=80):
    path=np.asarray(pts)
    axis=unit(np.gradient(path,axis=0))
    direction=V(0,0,1) if np.max(abs(axis@up))>.91 else up
    x=unit(np.cross(axis,direction));z=np.cross(x,axis)
    ang=np.linspace(0,2*pi,10)[None,:,None]
    n=x[:,None,:]*np.sin(ang)+z[:,None,:]*np.cos(ang)
    m.add(path[:,None,:]+r*n,k,n=n)
def spool(m,p,R=eye3,scale=1.):
    u=np.linspace(0,7.95*pi,105)
    cord(m,p+(np.stack([.29*np.cos(u),.35*np.sin(u),.012*u-.15],1)*scale)@R.T,.052*scale)
def bag(m,p):
    m.box(p+V(0,.31,0),(1.01,.58,.64),44)
    m.box(p+V(0,.648,-.278),(1.04,.50,.09),35,R=tilt(-.68))
    m.box(p+V(0,.62,.035),(.94,.045,.5),8)
    for i in [-1,1]:
        m.box(p+V(i*.335,.32,.01),(.088,.59,.658),35)
        m.box(p+V(i*.335,.436,.361),(.107,.10,.05),48)
    m.box(p+V(0,.33,.339),(.3,.18,.02),31)
    m.box(p+V(0,.33,.351),(.18,.047,.02),32)
    m.box(p+V(0,.33,.359),(.047,.137,.02),32)
def thread(m,hand,t,z0):
    u=np.linspace(0,1,38)
    pts=np.stack((hand[0]+.13*np.sin(12*u+t*2)*u, .052+(hand[1]-.052)*(1-u)**9,hand[2]+u*(z0-hand[2])),1)
    cord(m,pts,.041)
def audience(m,t,angry=False):
    for i,s in enumerate([d,a,b,c]):
        x=[-2.16,-.724,.687,2.15][i]
        p=V(x,0,-11.84+(i%3==0)*-.61)
        motion.react(m, t, s, p, -.13*x, phase=i, angry=angry, both=i==2, detail=detail)
def intro(m,t):
    ambient(m,t)
    if t<6.56 or 24.16<=t<25.28:
        hole(m,t,0,0,ease(2.46,3.35,t),1.14*ease(4.52,5.32,t),t-5.19)
        if t<4.64:
            u=ease(2.6,3.23,t)
            stand(m,t,kid,V(0,0,0),.08,'surprised' if t>2.58 else 'smile',[V(i*(.51+u*.28),1.54+.8*u+.16*sin(7*t+i),.22) for i in [-1,1]],.735,nod=.07+.32*u,turn=glance(t,.33,.8))
        else:swim(m,t,kid,0,0,t-4.88,sc=.735)
    elif t<9.44 or 21.12<=t<24.16 or 25.28<=t<28.68:
        audience(m,t,t>=21)
    elif t<16.64:
        p=V(0,0,-11)
        bag(m,p+V(.78,0,.67))
        u=ease(13.19,14.67,t)
        v=ease(15.08,16.24,t)
        hand=p+V(.53+.246*u,1.23-.55*u+1.06*v,.31+.44*u)
        h,H=stand(m,t,old,p,0,'determined' if t>10.67 else 'sad',[p+V(-.57,1.3,.44),hand],nod=.19+.36*u-.53*v,turn=.31*u-.48*v,lean=.12+.31*(u-v),bob=-.48-.23*(u-v))
        m.air.breath(h,H,t)
        spool(m,p+V(.78,.716+v*.825,.73),tilt((1-v)*1.43)@roll(-.33*v),.9)
        if v>.05:thread(m,p+V(1.032,.742+v*.75,.68),t,-11.2)
    elif t<21.12:
        u=ease(16.67,18.28,t)
        p=V(0,0,-10.67+max(0,t-18.27)*.69+.41*u)
        bag(m,V(1.16,0,-11.06))
        hands,h,H=prone(m,t,old,p,progress=u,look=glance(t,.19,.9))
        thread(m,hands[1],t,-11.5)
        m.air.breath(h,H,t)
    else:
        for i,s in [(-1,a),(1,b)]:
            motion.run(m,t-28.68,s,V(i*.687,0,-12.27-.09*i),expression='determined')
def line(m,x,y,t,sag=.07):
    u=np.linspace(0,1,30)[:,None]
    path=x+(y-x)*u
    path[:,1]=np.maximum(.042,path[:,1]-sag*np.sin(pi*u[:,0]))
    cord(m,path)
def rescue(m,t):
    ambient(m,t)
    if t<49.28:
        z=-7.86+.336*(t-38.56)+.047*sin(t*5)
        u=ease(44.54,45.79,t)*(1-ease(46.2,47.78,t))
        p=V(0,0,z)
        hands,h,H=prone(m,t,old,p,wide=u,look=glance(t,.18,1.1),mood='blink' if 40.39<t<40.53 else 'determined')
        thread(m,hands[1],t,-12.07)
        m.air.breath(h,H,t)
        if t>=46.24:
            hole(m,t,0,0,1,1.14,2.)
            swim(m,t,kid,0,0,4,sc=.735,yaw=pi)
    elif t<57.44:
        hole(m,t,0,0,1,1.14,2.)
        v=ease(49.28,50.82,t)
        r=ease(51.72,54.38,t)
        u=ease(55.32,57.32,t)
        p=V(-.43,0,-4.27+v*1.05-u*1.44)
        hands,h,H=prone(m,t,old,p,reach=.22+.78*r-.47*u,look=.22)
        thread(m,hands[1],t,-10.)
        end=lerp(hands[1]+V(.045,.1,.12),V(.01,.21,-.52),r)
        if t<54.3:end[1]+=.41*sin(r*pi)
        end=lerp(end,V(.12,.21,-3.86),u)
        if r>.001:
            grip=hands[1]
            vec=end-grip
            m.ball((end+grip)*.5,(.198,.51*np.linalg.norm(vec),.085),83,R=align(vec))
            line(m,grip+V(.18,.04,0),end+V(.19,.05,.03),t,.05)
        if t<55.32:
            swim(m,t,kid,.34,-.065,3,sc=.735,yaw=pi-.6,hold=end if t>54.16 else None)
        else:pull(m,t,kid,V(.34,0,-.065),V(.5,0,-3.55),end,u,.735)
    elif t<61.68:
        u=ease(57.95,61.53,t)
        # Lateral travel is perpendicular to both spines.
        for i,s in enumerate([old,kid]):
            p=V(0,0,-4.01-i*1.23-u*6.72)
            angle=(4*pi if i==0 else 6*pi)*u
            hands,h,H=prone(m,t,s,p,yaw=pi/2,sc=1 if not i else .735,rotate=angle+.00001,mood='squint' if u<.96 else 'smile')
            if not i:thread(m,hands[1],t,-12.2)
    else:
        hole(m,t,0,0,1,1.67,3)
        for i,s in enumerate([a,b]):
            u=ease(61.91+i*2.04,63.63+i*1.99,t)
            x=-.68+1.36*i
            grip=V(x-.27,.18,-.56-u*4.21)
            pull(m,t,s,V(x,0,0),V(x,0,-4.35),grip,u)
            if (i==0)==(t<63.83):
                line(m,V(-.56,.24,-7.6),grip,t,.11)
                hands,h,H=prone(m,t,old,V(-.89,0,-8.28-u*.25),reach=.6-.42*u)
                line(m,hands[1],V(-.56,.24,-7.6),t,.08)
