"""python3 mix_asva.py <voice.mp3> <out.wav>: voice + tanpura + temple sounds timed to scripts/asva-shots.txt"""
import sys; sys.argv, A = [sys.argv[0], sys.argv[1], sys.argv[2]], sys.argv
import subprocess, wave, numpy as np
from make import SR, bell, tanpura
R = np.random.default_rng(5); pcm = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", A[1], "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"], capture_output=True, check=True).stdout
v = np.frombuffer(pcm, np.float32).astype(float); v = v / np.abs(v).max() * .85; v = np.concatenate([v, np.zeros(int(SR * .75))]); n = len(v); fx = np.zeros(n); sh = {l.split()[0]: tuple(map(float, l.split()[1:])) for l in open("scripts/asva-shots.txt") if l[0] != "#"}
def add(x, t, g):
    i = int(t * SR); m = min(len(x), n - i)
    if m > 0: fx[i:i + m] += x[:m] * g
def ring(f, d, parts, dur): t = np.arange(int(SR * dur)) / SR; return sum(a * np.exp(-t * d * r ** .5) * np.sin(2 * np.pi * f * r * t) for r, a in parts) * np.minimum(1, t * 900)
chime = lambda f: ring(f, 3.0, [(1, 1), (2.76, .3), (5.4, .12)], 2)
def noise(dur, lo, hi):
    m = int(SR * dur); F = np.fft.rfft(R.normal(size=m)); q = np.fft.rfftfreq(m, 1 / SR); F *= np.exp(-((np.log(np.maximum(q, 1)) - np.log((lo * hi) ** .5)) / (np.log(hi / lo) / 2)) ** 2); x = np.fft.irfft(F, m); return x / np.abs(x).max()
def fade(x, a, b): e = np.ones(len(x)); i, j = int(a * SR), int(b * SR); e[:i] = np.linspace(0, 1, i); e[-j:] *= np.linspace(1, 0, j); return x * e
def drop(f): t = np.arange(int(SR * .16)) / SR; return np.sin(2 * np.pi * (f * t + f * 2.2 * t * t)) * np.exp(-t * 32) * np.minimum(1, t * 500)
def boom(dur=2.2, f0=95, f1=34): t = np.arange(int(SR * dur)) / SR; f = f1 + (f0 - f1) * np.exp(-t * 5); return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 1.9) * np.minimum(1, t * 200)
def riser(dur, lo, hi): x = noise(dur, lo, hi); return x * np.linspace(0, 1, len(x)) ** 2.5
Z = lambda s: sh[s]
def thunder(t, g=.5): add(boom(2.6, 80, 28), t, g); add(fade(noise(2.4, 40, 320), .03, 2.1), t, g * .55); add(fade(noise(.5, 900, 6000), .004, .45), t, g * .16)
def rain(a, b, g=.05): add(fade(noise(b - a + .3, 1400, 9000), .15, .25), a - .1, g)
def steps(a, b, rate, g=.16, ph=0.):                     # two footfalls in every walking cycle
    t = a + ph / rate
    while t < b: add(fade(noise(.16, 90, 900), .01, .13), t, g); add(boom(.25, 90, 50), t, g * .8); t += .5 / rate
def steel(t, g=.06): add(ring(1180, 2.2, [(1, 1), (1.47, .8), (2.09, .6), (2.9, .5), (4.1, .3)], 1.6), t, g); add(fade(noise(.45, 2500, 9000), .05, .38), t, g * .9)
a, b = Z("lock"); add(ring(620, 9, [(1, 1), (1.9, .8), (3.3, .6), (5.1, .4)], .5), a + .36, .22); add(fade(noise(.05, 900, 7000), .002, .045), a + .36, .4); add(boom(.5, 120, 60), a + .36, .35); [add(ring(1500 + 130 * k, 16, [(1, 1), (2.3, .5)], .25), a + .62 + .11 * k, .05) for k in range(3)]
add(fade(noise(3.3, 60, 420), .6, .8), .3, .07)
a, b = Z("dawn"); add(bell(), a + .9, .10); [add(chime(523 * 2 ** (q / 12)), a + 1.1 + .17 * i, .03) for i, q in enumerate((0, 4, 7, 12, 16))]
a, b = Z("flower"); add(drop(980), a + 1.3, .14)
a, b = Z("fort"); add(fade(noise(b - a, 120, 900), .5, .6), a, .07); [add(fade(ring(1900 + 300 * k, 14, [(1, 1)], .12), .02, .05), a + .5 + .55 * k, .016) for k in range(4)]
a, b = Z("who"); rain(a, b); thunder(a + .12, .34); steps(a, b, .62, .12, .15)
a, b = Z("name"); add(fade(noise(b - a, 300, 2600) * (R.random(int(SR * (b - a) )) > .3), .2, .3), a, .03)
a, b = Z("ashwa"); rain(a, b, .07); thunder(a + .06, .75)
a, b = Z("camp"); add(fade(noise(b - a, 80, 600), .2, .3), a, .06); steps(a, b, .80, .15, .1); add(riser(1.6, 80, 700), b - 1.6, .07)
a, b = Z("sleep"); [add(boom(.7, 62, 40), a + .1 + .62 * k + d, .30 * g) for k in range(2) for d, g in ((0, 1), (.17, .6))]
a, b = Z("slay"); steel(a + .15); add(riser(.8, 200, 2500), a + .1, .07); add(fade(noise(.22, 500, 5000), .05, .15), a + .88, .22); add(boom(2.0, 90, 30), a + .98, .65)
a, b = Z("krishna"); add(bell(), a + .05, .10); add(ring(174.6, .9, [(1, 1), (1.5, .6), (2, .4), (3, .2)], 2.4), a + .1, .05)
a, b = Z("gem"); add(riser(1.0, 400, 5000), a + .2, .06); [add(chime(784 * 2 ** (q / 12)), a + .4 + .1 * i, .032) for i, q in enumerate((0, 1, 6, 7, 12, 13))]
a, b = Z("curse"); rain(a, b); thunder(a + .35, .5); thunder(a + 1.2, .6)
a, b = Z("nodeath"); rain(a, b, .07); thunder(a + .30, .6); add(fade(noise(1.2, 250, 1400), .1, .6), a + .15, .05)
a, b = Z("wander"); add(fade(noise(b - a + .2, 140, 1100), .4, .5) * (.7 + .3 * np.sin(2 * np.pi * .5 * np.arange(int(SR * (b - a + .2))) / SR)), a, .09); steps(a, b, .92, .09)
a, b = Z("alive"); rain(a, b); steps(a, b, .68, .10); add(riser(1.45, 90, 900), a + .15, .22); add(fade(noise(.9, 90, 900), .02, .85), a + 1.58, .22)
a, b = Z("steps"); steps(a, b, .72, .13); add(fade(noise(b - a, 100, 500), .2, .3), a, .05)
a, b = Z("sorry"); add(bell(), a + .1, .08)
a, b = Z("ask"); add(bell(), a, .12); add(bell(), a + 1.0, .09)
a, b = Z("death"); [add(boom(.7, 62, 40), a + .15 + .9 * k + d, .26 * g) for k in range(2) for d, g in ((0, 1), (.2, .6))]; add(drop(820), a + 1.55, .13)
a, b = Z("believe"); [add(chime(523 * 2 ** (q / 12)), a + .2 + .2 * i, .03) for i, q in enumerate((0, 7, 12, 16))]
a, b = Z("end"); [add(bell(), a + .1 + 1.1 * k, .12) for k in range(3)]; add(ring(174.6, .9, [(1, 1), (1.5, .6), (2, .4), (3, .2)], 3.2), a + .2, .07); [add(fade(noise(.35, 250, 1700), .06, .25), a + .1 + .055 * i, .02) for i in range(16)]
for s, (a, b) in sh.items():
    if a: add(fade(noise(.36, 250, 1800), .2, .15), a - .2, .026)
mus = tanpura(n) * .1; f = int(1.2 * SR); mus[:f] *= np.linspace(0, 1, f); mus[-f:] *= np.linspace(1, 0, f); env = np.convolve(np.abs(v), np.ones(4800) / 4800, "same"); duck = 1 - .45 * np.clip(env / .08, 0, 1); x = np.clip(v + (mus + fx) * duck, -1, 1)
with wave.open(A[2] + ".tmp", "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32000).astype("<i2").tobytes())
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "wav", "-i", A[2] + ".tmp", "-af", "loudnorm=I=-14:TP=-1.5", "-ar", str(SR), A[2]], check=True)
