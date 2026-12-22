"""Score and effects for the toon example. python examples/toon/sound.py -> out/mix.wav"""
import sys
from pathlib import Path

P = Path(__file__).resolve().parent
sys.path[:0] = [str(P.parents[1])]
from engine.audio.studio import studio

S = studio(11, seed=5)
S.section(0, 3.6, ("Dm", "Gm", "A7"), 4, "sneak", 1., [(0, 74, 1), (2, 77, 1), (4, 79, .5), (5, 82, 1), (8, 81, 1), (10, 76, 1)])
S.section(3.6, 5.63, ("Dm", "Bb"), 4, "oompah", .9)
S.strings(5.63, (38, 57, 62, 65), 1.7, .018, .02, .5, 9)
S.section(7.6, 10.4, ("G", "D"), 4, "oompah", 1., [(0, 79, .5), (1, 83, .5), (2, 86, 1), (4, 85, .5), (5, 81, .5), (6, 86, 1.5)], "reed")
S.whoosh(1.1, .5, .06)                                  # through the window
S.gasp(1.25, .03)
S.whoosh(3.6, .4, .06)                                  # into the apron, out of the coat
S.boom(5.63, .22)
S.metal(6.13, .08, .2, 700, .5)
for k in range(3):                                      # cards land
    S.wood(8.90 + k * 1.25 / 3, .09, .3, 260)
for k in range(8):
    S.step(8.0 + k / 2.2, .025, -.4)

if __name__ == "__main__":
    S.mixdown(P / "voice.mp3", P / "out/mix.wav")
