"""Joins out/NAME.mp4 and out/mix.wav into the deliverable."""
import subprocess, sys
from pathlib import Path
O = Path(__file__).resolve().parent / "out"
subprocess.check_call(["ffmpeg", "-v", "error", "-y", "-i", str(O / f"{sys.argv[1]}.mp4"), "-i", str(O / "mix.wav"), "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "fast", "-crf", "20", "-maxrate", "9M", "-bufsize", "18M", "-pix_fmt", "yuv420p",
                       "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
                       "-c:a", "aac", "-b:a", "256k", "-t", "94.6", "-movflags", "+faststart", str(O / "Dogru-Aci.mp4")])
