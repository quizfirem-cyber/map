"""python3 mix_neel.py <voice.mp3> <out.wav>: voice + tanpura + temple sounds timed to scripts/neel-shots.txt"""
import sys; sys.argv, A = [sys.argv[0], sys.argv[1], sys.argv[2]], sys.argv
import subprocess, wave, numpy as np
from make import SR, bell, tanpura
R = np.random.default_rng(5); pcm = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", A[1], "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"], capture_output=True, check=True).stdout
v = np.frombuffer(pcm, np.float32).astype(float); v = v / np.abs(v).max() * .85; n = len(v); fx = np.zeros(n); sh = {l.split()[0]: tuple(map(float, l.split()[1:])) for l in open("scripts/neel-shots.txt") if l[0] != "#"}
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
for s in ("drip", "neel", "seva", "end"): add(bell(), sh[s][0], .11)
def drops(s, off, g=.12):                                # drops land when the picture shows them landing
    a, b = sh[s]
    for k in range(40):
        t = k * .55 + .605 - off
        if 0 <= t < b - a: add(drop(900 + 90 * (k % 3)), a + t, g)
drops("drip", .28, .15); drops("why", .33, .15); drops("seva", 0, .11)
add(riser(2.0, 60, 400), sh["why"][1] - 2.0, .10)
a, b = sh["churn"][0], sh["pullb"][1]; add(fade(noise(b - a + .4, 180, 1500), .5, .5) * (.7 + .3 * np.sin(2 * np.pi * .38 * np.arange(int(SR * (b - a + .4))) / SR)), a - .1, .075)      # churning water
for k in range(5): add(boom(.9, 70, 45), a + .3 + k * 1.31, .13)
a, b = sh["poison"]; add(boom(), a + .12, .5); add(fade(noise(b - a, 50, 420), .1, .7), a, .16); add(fade(noise(1.6, 600, 4000), .05, 1.2), a + .1, .05)
a, b = sh["worlds"]; add(fade(noise(b - a, 45, 260), .4, .5), a, .16); add(fade(noise(b - a, 900, 5000) * (R.random(int(SR * (b - a))) > .4), .4, .5), a, .025)      # fire
a, b = sh["flee"]; add(fade(noise(b - a, 150, 1500), .1, .5), a, .07); add(boom(1.2, 80, 40), a, .3)
a, b = sh["step"]; [add(boom(.8, 75, 38), a + .25 + .62 * k, .30) for k in range(3)]; add(ring(174.6, .9, [(1, 1), (1.5, .6), (2, .4), (3, .2)], 2.4), a + .1, .05)
a, b = sh["drink"]; add(riser(1.6, 200, 2200), a + .1, .05)
a, b = sh["throat"]; [add(boom(.7, 62, 40), a + .15 + .9 * k + d, .30 * g) for k in range(4) for d, g in ((0, 1), (.2, .6))]      # heartbeat
a, b = sh["blue"]; [add(chime(523 * 2 ** (q / 12)), a + .1 + .16 * i, .035) for i, q in enumerate((0, 4, 7, 12, 16, 19))]
a, b = sh["pour"]; add(fade(noise(b - a - .9, 500, 5200), .5, .7), a + 1.1, .055); add(fade(noise(b - a - 1.6, 3500, 9000), .8, .9), a + 1.7, .018)      # poured water, steam
a, b = sh["pain"]; [add(boom(.7, 62, 40), a + .1 + 1.0 * k + d, .26 * g) for k in range(3) for d, g in ((0, 1), (.2, .6))]
for s, base, m in (("smile", 523, 6), ("send", 784, 8)):
    a, b = sh[s]
    for i in range(m): add(chime(base * 2 ** ([0, 4, 7, 12, 16, 19, 24, 28][i] / 12)), a + .2 + (b - a) * i / m * .8, .03)
a, b = sh["end"]
for i in range(10): add(fade(noise(.35, 250, 1700), .06, .25), a + .3 + .13 * i, .025)
for s, (a, b) in sh.items():
    if a: add(fade(noise(.36, 250, 1800), .2, .15), a - .2, .026)
mus = tanpura(n) * .1; f = int(1.2 * SR); mus[:f] *= np.linspace(0, 1, f); mus[-f:] *= np.linspace(1, 0, f); env = np.convolve(np.abs(v), np.ones(4800) / 4800, "same"); duck = 1 - .45 * np.clip(env / .08, 0, 1); x = np.clip(v + (mus + fx) * duck, -1, 1)
with wave.open(A[2] + ".tmp", "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32000).astype("<i2").tobytes())
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "wav", "-i", A[2] + ".tmp", "-af", "loudnorm=I=-14:TP=-1.5", "-ar", str(SR), A[2]], check=True)
