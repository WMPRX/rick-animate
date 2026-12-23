"""Original score, synthesized foley and the final mix. Every time comes from the shots and words, so a new voice retimes it.
The clue is audible too: the same wheel squeaks in every barrow shot from the first second.
python stories/elarabasi/sound.py  ->  out/mix.wav"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parents[1])]
import scene as F
from engine.audio.studio import studio

C, find = F.CUT, F.find
S = studio(F.scene.length, seed=1907)
globals().update(vars(S))
order = sorted(C, key=C.get)
after = {n: C[order[i + 1]] if i + 1 < len(order) else F.END for i, n in enumerate(order)}


def bars(a, b, chords, groove, v=1., tune=None, voice="pizz", tv=1., want=1.9, beats=4):
    """Repeat or cut the chord list so a bar stays near `want` seconds, whatever the voice does."""
    n = max(1, round((b - a) / want))
    ch = [chords[i % len(chords)] for i in range(n)]
    if tune:
        span = len(chords) * beats
        tune = [(p + r * span, k, l) for r in range(n // len(chords) + 1) for p, k, l in tune if p + r * span < n * beats - .2]
    section(a, b, ch, beats, groove, v, tune, voice, tv)


def squeak(a, b, v=.030, pan=0., rate=.95, f=560):
    """The barrow: two-note wheel squeak, tyre rumble, his steps."""
    t = a + .12
    while t < b - .2:
        creak(t, .16, v, f, pan); creak(t + .24, .13, v * .7, f * 1.34, pan)
        t += 1 / rate
    ambience(a, b, 60, 260, .010)
    t = a + .05
    while t < b:
        step(t, .024, pan); t += 1 / 1.9


def sift(a, b, v=.02):
    """Sand running through mesh, in the rhythm of the shake."""
    k = 0
    while a + k * .21 < b:
        noise(a + k * .21, .07, 2200, 8000, v, (-1) ** k * .3, .03); k += 1


def grunt_laugh(a, b, n, v):
    if b > a + .3:
        laugh(a, b, n, v)


# ------------------------------------------------------------------ score
WALK = [(0, 74, .5), (.5, 78, .5), (1, 81, 1), (2, 79, .5), (2.5, 78, .5), (3, 76, 1), (4, 79, .5), (4.5, 83, .5), (5, 86, 1), (6, 83, 1), (7, 79, 1),
        (8, 81, .5), (8.5, 78, .5), (9, 74, 1), (10, 78, 1), (11, 81, 1), (12, 79, .5), (12.5, 76, .5), (13, 73, 1), (14, 74, 1.5)]
CLUE = [(0, 74, 1), (1, 77, .5), (1.5, 76, .5), (2, 74, 1), (3, 69, 1), (4, 70, 1), (5, 74, .5), (5.5, 73, .5), (6, 70, 1), (8, 67, 1), (9, 70, .5), (9.5, 69, .5), (10, 67, 1), (12, 73, 1), (13, 76, 1), (14, 79, 1)]
MOCK = [(0, 67, .5), (.5, 70, .5), (1, 74, .5), (1.5, 70, .5), (2, 75, 1), (3, 74, 1), (4, 72, .5), (4.5, 75, .5), (5, 79, .5), (5.5, 75, .5), (6, 78, 1), (7, 74, 1)]
YEARS = [(0, 81, 1), (1, 78, 1), (2, 74, 1), (3, 83, 1), (4, 79, 1), (5, 76, 1), (6, 81, 1), (7, 78, 1), (8, 74, 1), (9, 76, 1), (10, 73, 1), (11, 69, 1)]

T10, T11, T12, T13 = F.T10, F.T11, F.T12, F.T13
bars(0, C["suphe"], ("D", "G", "D", "A"), "oompah", .95, WALK, "reed", .9)
bars(C["suphe"], C["elek"], ("Dm", "Gm", "A7"), "sneak", .9, [(p, n, l) for p, n, l in CLUE if p < 12])
bars(C["elek"], C["dedektor"], ("Dm", "Bb", "Gm", "A7"), "sneak", 1.05, CLUE)
bars(C["dedektor"], C["cuval"], ("Gm", "A7"), "sneak", 1.1, [(0, 82, .5), (1, 81, .5), (2, 79, .5), (3, 78, .5), (4, 79, .5), (5, 76, .5), (6, 79, .5), (7, 81, .5)])
riser(C["cuval"] - .1, max(.4, F.RIP - C["cuval"] + .1), .04)
timp(F.RIP, .20); strings(F.RIP, (38, 50, 57, 62), .5, .018, .02)
b = C["bombos"]
for i, n in enumerate((69, 68, 67, 62)):                    # the sad clarinet
    reed(b + .10 + .34 * i, n, .30 if i < 3 else .75, .036, -.1, .004 if i < 3 else .016)
bass(b + 1.12, 38, .10, .5)
bars(C["gulme"], C["bahar"], ("Gm", "Eb", "Gm", "D"), "oompah", 1., [(p + r * 8, n - 3 * (r and p > 4), l) for r in (0, 1) for p, n, l in MOCK], "reed", 1.)
bars(C["bahar"], C["emekli"], ("D", "G", "Em", "A"), "waltz", .9, YEARS, "bell", 1., want=1.55, beats=3)
strings(C["guz"], (50, 57, 62, 66), C["emekli"] - C["guz"] - .3, .008, .8, .5)
bars(C["emekli"], C["canta"], ("G", "D", "A", "D"), "oompah", .8, [(p, n + 5 if p < 4 else n, l) for p, n, l in WALK], "reed", .8)
strings(C["canta"], (43, 55, 62, 67), after["canta"] - C["canta"], .011, .4)
strings(C["yaklas"], (38, 50, 57, 62), after["yaklas"] - C["yaklas"], .011, .6)
bars(C["yaklas"], C["fisilti"], ("Dm", "Gm"), "sneak", .7)
for n, chord in (("fisilti", (43, 58, 62, 67)), ("yemin", (39, 58, 63, 67)), ("gercek", (38, 57, 62, 65))):
    strings(C[n], chord, after[n] - C[n] - .1, .011, .5, .5)
strings(C["soru"], (45, 57, 61, 67), after["soru"] - C["soru"], .012, .2, .3, 8, 1700, 1.1)
riser(C["soru"] + .5, max(.5, after["soru"] - C["soru"] - .5), .035)
# he keeps them waiting: only a clock and one note
t = C["goz"] + .1
while t < T11 - .25:
    if abs(t - F.WINK) > .2:
        pizz(t, 50, .030, .2, .1)
    t += .5
for i, n in enumerate((86, 90, 93, 98)):
    bell(F.WINK + .05 * i, n, .046, .3, .7)
riser(T11 - .9, .88, .045, 400, 8000)
# the answer
timp(T11, .24); strings(T11, (38, 50, 57, 62, 66), .9, .026, .02, .5, 0, 3200)
for i, n in enumerate((62, 66, 69, 74, 78, 81)):
    reed(T11 + .07 * i, n, .10 if i < 5 else .65, .032, .1)
for i in range(10):
    bell(T11 + .25 + .06 * i, (74, 78, 81, 86, 90)[i % 5] + 12 * (i > 4), .018, -.5 + .1 * i, .5)
timp(F.FREEZE, .22, 33); strings(F.FREEZE, (86, 87, 93), max(.4, C["dok"] - F.FREEZE - .1), .006, .02, .3, 13, 5200)
bars(C["dok"], C["dikkat"], ("D", "G", "A", "D"), "oompah", 1.1, WALK, "reed", 1.05, want=1.75)
bars(C["dikkat"], C["kilit"], ("Dm", "Eb"), "sneak", .9, [(0, 74, 1), (1, 77, 1), (2, 81, 1), (3, 80, 1), (4, 79, .5), (5, 82, .5), (6, 79, 1)])
bars(C["kilit"], C["neyin"], ("Dm", "Gm", "A7"), "sneak", 1., [(p, n, l) for p, n, l in CLUE if p < 12])
strings(C["dikkat"], (38, 45, 53), C["neyin"] - C["dikkat"], .010, .8, .3, 0, 1100, .8)
sh = find("neyin") - .05
strings(C["neyin"], (45, 57, 64), max(.4, sh - C["neyin"]), .011, .3)
strings(sh, (43, 55, 62, 66, 71), after["neyin"] - sh, .015, .25, .5, 0, 2600)
for i in range(16):
    bell(sh + i * .085, (67, 71, 74, 79, 83, 86)[i % 6] + 12 * (i > 9), .020, -.6 + .08 * i, .6)
bars(C["cukur"], C["geri1"], ("Dm", "Gm", "Bb", "A7"), "sneak", .9, CLUE, "pizz", .7)
strings(C["cukur"] + 1.2, (38, 45, 50), after["cukur"] - C["cukur"] - 1.4, .012, .8, .3, 0, 900)
bars(C["geri1"], C["son"], ("G", "A"), "drive", 1.1, want=F.STEP * 2)
riser(C["geri1"], max(.5, C["son"] - C["geri1"] - .02), .035)
last = find("geçenlerdir")
bars(C["son"], F.END, ("D", "D"), "oompah", .95, WALK[:6] + [(4, 78, .5), (4.5, 81, .5), (5, 86, 1.6)], "reed", .95, want=(F.END - C["son"]) / 2)


# ------------------------------------------------------------------ foley
HARD = [n for n in order if n not in ("teker", "yaz", "guz", "kis", "cevap", "don", "geri1", "geri2", "geri3", "geri4", "fisilti", "soru")]
for i, n in enumerate(HARD):
    whoosh(C[n] + .02, .34, .016, (-1) ** i * .4)
for n in ("teker", "kapi", "kum", "bombos", "gulme", "alay", "bahar", "yaz", "guz", "kis", "dok", "cukur", "son"):
    e = after[n] if n != "dok" else F.DUMP - .1
    squeak(C[n], e, dict(teker=.050, son=.050, bombos=.022, cukur=.022, gulme=.022).get(n, .034), dict(gulme=-.4, bombos=-.5).get(n, 0))
for i in range(4):                                          # rewind: tape chirp and a turnstile clack at each season
    a = C[f"geri{i + 1}"]
    wood(a, .10, (-1) ** i * .4, 230); metal(a, .035, 0, 900, .12); squeak(a, a + F.STEP, .040, 0, 2.)
    for k in range(5):
        tone(a + .04 * k, 1500 - 170 * k + 60 * i, .010, .02, .3, .4)

ambience(0, C["suphe"], 1800, 5200, .0016); ambience(C["bahar"], C["guz"], 1800, 5200, .0016)
for a in (.6, 1.15, 2.7, C["kapi"] + .9, C["bahar"] + .4, C["bahar"] + .9, C["son"] + .8):         # birds
    for k in range(3):
        tone(a + .09 * k, 2700 + 260 * (k % 2), .010, .03, .6, .18)
creak(C["kapi"] - .05, .7, .05, 240, -.3); metal(C["kapi"] + .7, .05, -.3, 520, .25)               # barrier
sift(C["kum"], C["suphe"], .008)
for i in range(3):                                          # three officers lean in
    wood(C["suphe"] + .15 + .15 * i, .035, (-.5, .5, 0)[i], 210)
whoosh(C["mercek"] + .3, .3, .03); metal(C["mercek"] + .55, .045, .2, 1500, .35)
sift(C["elek"], C["elek2"], .030)
boom(C["elek2"] + .12, .05); wood(C["elek2"] + .15, .05)
tone(find("bile") + .05, 330, .03, .12, 0, -.2)
for k in range(9):                                          # day counter flaps
    wood(C["dedektor"] + .3 + .045 * k, .040, .3, 700 + 30 * (k % 3))
k = .75
while C["dedektor"] + k < C["cuval"] - .05:                 # detector: same clock as the lamp
    if int(k * 5.5) != int((k - .02) * 5.5):
        tone(C["dedektor"] + k, 1320, .020, .035, .1)
    k += .02
for k in range(4):
    creak(C["cuval"] + .05 + .12 * k, .1, .035, 420 + 40 * k)
noise(F.RIP - .06, .10, 900, 6000, .10, 0, .03); boom(F.RIP, .16); noise(F.RIP + .05, .30, 1500, 7000, .045, 0, .02); gasp(F.RIP + .2, .03)
sift(F.RIP + .5, C["bombos"] + 1.2, .014)
for k in range(2):                                          # coughs
    noise(C["bombos"] + .75 + .17 * k, .05, 600, 2300, .03, .3, .02)
grunt_laugh(C["gulme"] + .3, find("başladı") + .9, 5, .030)
wood(C["papatya"] + .5, .05, .1, 420); bubble(C["papatya"] + .62, .05, 300); bubble(C["papatya"] + .74, .05, 420)          # daisy pops up
grunt_laugh(find("diye") - .1, C["bahar"] - .05, 8, .034)
for n in ("bahar", "yaz", "guz", "kis"):                    # the counter whirls
    for k in range(12):
        wood(C[n] + .08 + .055 * k + .0025 * k * k, .022, .4, 760 + 40 * (k % 3))
for a, b, f in ((C["yaz"], C["guz"], 4600),):               # cicadas
    ambience(a, b, f, f + 900, .004)
fog(C["guz"], after["guz"], .012); fog(C["kis"], after["kis"], .020)
e = find("emeklilik")
noise(e + .03, .05, 500, 5000, .09); boom(e + .03, .08); noise(e + .1, .5, 3000, 9000, .012)       # party popper
reed(e + .12, 81, .30, .03, .5, .03); reed(e + .20, 85, .28, .025, -.5, .03)
z = find("toplamadan") + .3
wood(C["canta"] + .5, .03, 0, 160); wood(C["canta"] + .95, .03, .1, 150); creak(z - .2, .25, .04, 340); wood(z + .1, .08, 0, 130); metal(z + .16, .04, .1, 1300, .1)
for k in range(int(2.0 * max(0, find("fısıldadı") - .35 - C["yaklas"]))):
    step(C["yaklas"] + .1 + .5 * k, .040, -.4 + .06 * k)
ambience(C["yaklas"], T11 - .1, 3900, 4700, .0016)          # evening crickets
whoosh(C["yemin"] + .25, .3, .03); wood(C["gercek"] + .30, .07, 0, 110); wood(C["gercek"] + .38, .05, 0, 120)
tone(F.WINK, 1760, .05, .10, .2); tone(F.WINK + .07, 2637, .045, .22, .2)
whoosh(T11 - .05, .5, .07); boom(T11, .20); metal(T11 + .08, .10, 0, 390, .5)
wood(T12 + .22, .06, 0, 320); whoosh(T12 + .45, .3, .03); tone(T12 + .25, 500, .03, .10, 0, .8)                      # cap jumps
boom(F.FREEZE, .16)
for k in range(16):
    metal(F.FREEZE + .5 * rng.random() ** 1.5, .010 + .012 * rng.random(), rng.uniform(-.6, .6), rng.uniform(1900, 4200), .06)
noise(F.FREEZE, .14, 2500, 9000, .05)
d = F.DUMP
creak(d - .1, .5, .05, 300); noise(d + .15, .45, 700, 5200, .055, -.2, .12); boom(d + .5, .07); metal(d + .62, .05, -.2, 420, .3)
for k in range(5):                                          # coins, then a market seen from above
    metal(C["sat"] + .12 * k + .05, .035, .1, 2300 + 210 * k, .16)
wood(C["sat"] + .12, .05, 0, 260); whoosh(C["sat"] + 1.05, .9, .05, 0, 150, 1300)
for k in range(12):
    metal(C["sat"] + 1.1 + .07 * k, .010 + .001 * k, rng.uniform(-.7, .7), 640 + 45 * k, .10)
for i in range(3):
    metal(C["dikkat"] + .18 + .16 * i, .028, (-.5, 0, .5)[i], 1500 + 200 * i, .3)
t = C["dikkat"] + .7
while t < C["neyin"]:                                       # sight lines ticking onto the sand
    tone(t, 980, .006, .02, rng.uniform(-.5, .5)); t += .24
whoosh(C["neyin"] + 1.1, .6, .04); whoosh(C["cukur"] + 1.6, 1.0, .05, 0, 130, 1100)
t = C["cukur"] + 2.1; k = 0
while t < C["geri1"] - .1:                                  # digging
    noise(t, .06, 400, 3200, .040, (-1) ** k * .4, .01); wood(t, .035, (-1) ** k * .4, 140); t += .52; k += 1
w = F.WORDS[-1]["e"] - .55
tone(w, 1760, .045, .10, .2); tone(w + .07, 2637, .04, .22, .2)


if __name__ == "__main__":
    S.mixdown(HERE / "voice.mp3", HERE / "out/mix.wav")
