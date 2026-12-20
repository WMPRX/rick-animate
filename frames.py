from engine.renderer import Renderer
from engine.review import grid
from pathlib import Path
import time,runpy,cv2 as cv,sys,json,os
s=runpy.run_path('stories/buz/scene.py')['scene']
p=Path('../frames');p.mkdir(exist_ok=True)
r=Renderer(s,int(os.getenv('INNER',576)),[])
t=time.time()
for segment in sys.argv[1:]:
 a,b=map(float,segment.split('-'))
 for j,i in enumerate(range(round(a*30),round(b*30))):
    if (p/f'{i:05}.jpg').exists() and not os.environ.get('FIX'):continue
    v=r.draw(i,still=True)
    cv.imwrite(str(p/f'{i:05}.jpg'),v,[1,97])
    if j%60==0:print(i,round(i/30,2),round(time.time()-t,2),flush=True)
