import time,subprocess,sys
from captions import *
from engine.review import grid
from engine.audio import ffmpeg
(root/"out").mkdir(parents=True, exist_ok=True)
cv.setNumThreads(1)
frames=Path('../frames')
def draw(i,w):
    im=cv.imread(str(frames/f'{i:05}.jpg'))
    if im is None:raise ValueError(i)
    im=cv.resize(im,(w,w*16//9),interpolation=cv.INTER_CUBIC if w>=576 else cv.INTER_AREA)
    add(im,i)
    if i>2744: im=cv.convertScaleAbs(im,alpha=1.-ease(2744,2760,i))
    return im
if sys.argv[1]=='sheet':
    a=int(sys.argv[2]);b=int(sys.argv[3])
    items=[(f'{i}s',draw(i*30,180)) for i in range(a,b)]
    grid(items,str(root/'out/grid.jpg'),8)
else:
    w=1080 if sys.argv[1]=='main' else 540
    h=w*16//9
    output='../Ince-Buz.mp4' if w==1080 else 'stories/buz/out/draft.mp4'
    cmd=[ffmpeg(),'-v','error','-y','-f','rawvideo','-pixel_format','bgr24','-s',f'{w}x{h}','-r','30','-i','-','-i','../sound.wav','-c:v','libx264','-threads','2','-preset','veryfast','-crf','18','-vf','scale=out_color_matrix=bt709,format=yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','224k','-metadata','title=İnce Buz','-metadata:s:a:0','language=tur','-movflags','+faststart',output]
    p=subprocess.Popen(cmd,stdin=subprocess.PIPE)
    start=time.monotonic()
    for i in range(2760):
        if i%300==0:print(i,round(time.monotonic()-start,2),flush=True)
        p.stdin.write(draw(i,w).tobytes())
    p.stdin.close()
    assert p.wait()==0
