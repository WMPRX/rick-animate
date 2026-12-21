"""Joins out/NAME.mp4 and out/mix.wav into the deliverable."""
import subprocess, sys
from pathlib import Path
O = Path(__file__).resolve().parent / "out"
subprocess.check_call(["ffmpeg", "-v", "error", "-y", "-i", str(O / f"{sys.argv[1]}.mp4"), "-i", str(O / "mix.wav"), "-map", "0:v", "-map", "1:a", "-c:v", "copy",
                       "-c:a", "aac", "-b:a", "256k", "-t", "94.6", "-movflags", "+faststart", str(O / "Dogru-Aci.mp4")])
