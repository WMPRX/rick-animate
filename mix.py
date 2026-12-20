from engine.audio import mix
import runpy
from pathlib import Path
s=runpy.run_path('stories/buz/scene.py')['scene']
mix(s,Path('stories/buz/voice.mp3'),s.frames(),Path('../sound.wav'))
