import runpy, json,sys, time
import numpy as np,cv2 as cv
from engine.camera import metrics
from engine.checks import _contacts,_head,_pairs,_save
from engine.renderer import Renderer
from pathlib import Path
s=runpy.run_path('stories/buz/scene.py')['scene']
folder=Path('stories/buz/out')
if sys.argv[1]=='motion':
    rows=[]
    camera={}
    for sh in s.shots:
        fs=s.frames(sh.name)
        x=metrics(sh,np.array(fs)/30)
        x['passed']=bool(x['isolated_jerk_pct']<5 and x['isolated_rotation_deg']<.1)
        camera[sh.name]=x
        data=_contacts(s,sh,fs)
        peak=max([max(a['heel_px'],a['toe_px']) for a in data]+[0.])
        print(sh.name,x['passed'],len(data),peak,flush=True)
        rows.extend(data)
    peak=max(max(x['heel_px'],x['toe_px']) for x in rows)
    held=sum(x['held'] for x in rows)
    feet=dict(max_px=peak,samples=len(rows),held=held,passed=bool(peak<2 and held>0))
    _save(folder/'motion.json',dict(camera=camera,feet=feet))
else:
    # Reuse the existing frames. Draw geometry only to identify cheek/edge pixel pairs.
    r=Renderer(s,540,[])
    r.mask_only=True
    heads={spec.name:_head(r,spec) for spec in s.cast}
    paired={spec.name:[] for spec in s.cast}
    for i in s.frames()[::6]:
        r._select(s.shot(i))
        r._exposure(i/30,1)
        mask=r._mask()
        mask[int(.58*r.h):int(.79*r.h)]=0
        frame=cv.imread(f'../frames/{i:05}.jpg')
        frame=cv.resize(frame,(r.w,r.h),interpolation=cv.INTER_AREA)
        for idx,name in enumerate(paired,1):
            paired[name].extend(_pairs(frame,mask,idx))
        if i%300==0:print(i,flush=True)
    rim={}
    for name,pairs in paired.items():
        if pairs:
            a,b=np.array(pairs).T
            gain=100*np.median(a/np.maximum(b,1e-6)-1)
            rim[name]=dict(rim_y=np.median(a),cheek_y=np.median(b),samples=len(a),gain_pct=gain,passed=bool(gain>=20))
        else:rim[name]=dict(samples=0,passed=False)
    print(rim)
    _save(folder/'light.json',dict(head=heads,rim=rim))
