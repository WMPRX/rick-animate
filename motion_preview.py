"""Render the movement sample without regenerating or uploading narration."""
from pathlib import Path
import runpy
import subprocess
import sys
import cv2 as cv
from engine.renderer import Renderer
from engine.covers import title
from engine.export import caption
from engine.review import grid
from engine.audio import ffmpeg

project=Path("examples/references" if "--references" in sys.argv else "examples/motion")
demo=runpy.run_path(str(project/"scene.py"))
scene=demo["scene"]
out=project/"out"
out.mkdir(exist_ok=True)
starts=demo.get("caption_starts", [shot.start for shot in scene.shots])
words=[dict(w=label, s=start, e=end-.27) for label,start,end in
       zip(demo["titles"], starts, [*[shot.start for shot in scene.shots[1:]], scene.length], strict=True)]
r=Renderer(scene,540,[])
def sample(i):
    frame=r.draw(i,still=True)
    word=next(w for w in reversed(words) if w["s"]<=i/30)
    if "--references" in sys.argv:
        caption(frame,i/30,words)
    else:
        title(frame,dict(title=[word["w"]],size=.108,top=.105))
    return frame
try:
    if "--stills" in sys.argv:
        grid([(str(t),cv.resize(sample(round(t*30)),(180,320),interpolation=cv.INTER_AREA))
              for t in ([.15,.77,1.1,1.46,1.96,2.15,2.41,2.97,3.12,4,4.2,4.54,4.68,4.92,5.75] if "--references" in sys.argv else [.33,1.7,2.7,3.91,4.7,5.6,6.48,7.33,7.7,8.55,9.42,10.4,10.6,11.65,12.4,13.4,13.7,14.52,15.32,15.89])],
              out/"poses.jpg",5)
    else:
        cmd=[ffmpeg(),"-v","error","-y","-f","rawvideo","-pixel_format","bgr24","-s","540x960",
             "-r","30","-i","-","-c:v","libx264","-preset","veryfast","-threads","2",
             "-pix_fmt","yuv420p","-crf","17","-movflags","+faststart",str(out/("Referanslar.mp4" if "--references" in sys.argv else "Hareketler.mp4"))]
        with subprocess.Popen(cmd,stdin=subprocess.PIPE) as proc:
            for i in scene.frames():
                proc.stdin.write(sample(i).tobytes())
                if i%60==0:print(i,flush=True)
            proc.stdin.close()
            if proc.wait():
                raise RuntimeError("FFmpeg encode failed")
finally:
    r.ctx.release()
