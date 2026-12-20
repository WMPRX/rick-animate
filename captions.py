from pathlib import Path
from engine.export import _label
from engine.core import ease
import numpy as np,cv2 as cv,json
from functools import lru_cache
from bisect import bisect_right
root=Path('stories/buz')
words=json.loads((root/'words.json').read_text())
starts=[0,2,4,6,7,10,11,13,15,16,18,19,20,22,23,24,26,29,31,32,33,36,37,39,40,41,43,44,45,47,48,49,51,52,53,54,55,56,59,60,62,64,66,67,68,69,70,72,74,75,76,79,81,83,84,85,87,88,89,91,92,93,95,96,98,99,100,102,104,105,107,108,109,110,112,114,115,116,117,119,121,122,124,125,127,128,129,131,134,136,138,140,141,142,144,145,147,148,149,150,152,154,155,156,157,159,160,161,162,163,165,167,168,170,171,173,174,176,177,178,179,180,181,182,184,185,186,187,188,189,190]
starts=[x for x in starts if x not in (52,55,66,68,84,108,110,115,141,156,161,184,189)]
lines=[]
for i,j in zip(starts,starts[1:]):
    start=words[i]['s']
    end=min(words[j]['s'] if j<len(words) else 91.78,words[j-1]['e']+.36)
    txt=' '.join(w['w'] for w in words[i:j]).strip('"')
    lines.append((start,end,txt))
def stamp(t):
    ms=round(t*1000)
    return f'00:{ms//60000:02}:{ms//1000%60:02},{ms%1000:03}'
timings=[x[0] for x in lines]
@lru_cache(36)
def label(txt,w,age):
    im=_label(txt)
    scale=min(.000418*w,.832*w/im.shape[1])*[.942,1.036,1.019,1.][age]
    tmp=cv.resize(im,None,fx=scale,fy=scale,interpolation=cv.INTER_AREA)
    return tmp[:,:,2::-1].astype('f'),tmp[:,:,3:].astype('f')/255
def add(im,i):
    h,w=im.shape[:2]
    t=i/30
    s,e,txt=lines[bisect_right(timings,t+.016)-1]
    if t<e:
        col,alpha=label(txt,w,max(0,min(3,i-round(30*s))))
        hh,ww=alpha.shape[:2]
        x=(w-ww)//2
        y=round(h*(.74 if 18.72<=s<21.12 or 36.3<=s<46.24 or 68.56<=s<74.56 else .699))-hh//2
        a=im[y:y+hh,x:x+ww]
        a[:]=a+(col-a)*alpha
    return im
if __name__=='__main__':
    Path('../Ince-Buz.srt').write_text(''.join(f'{i+1}\n{stamp(s)} --> {stamp(e)}\n{txt}\n\n' for i,(s,e,txt) in enumerate(lines)))
    print(' / '.join(txt for s,e,txt in lines));print(len(lines),[(round(e-s,2),txt) for s,e,txt in lines if e-s<.34])
