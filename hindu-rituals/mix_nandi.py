"""python3 mix_nandi.py <voice.mp3> <out.wav>: voice + tanpura + temple sounds timed to scripts/nandi-shots.txt"""
import sys; sys.argv, A = [sys.argv[0], sys.argv[1], sys.argv[2]], sys.argv
import subprocess, wave, numpy as np
from make import SR, bell, tanpura
R = np.random.default_rng(5); pcm = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", A[1], "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"], capture_output=True, check=True).stdout
v = np.frombuffer(pcm, np.float32).astype(float); v = v / np.abs(v).max() * .85; n = len(v); fx = np.zeros(n); sh = {l.split()[0]: tuple(map(float, l.split()[1:])) for l in open("scripts/nandi-shots.txt") if l[0] != "#"}
def add(x, t, g):
    i = int(t * SR); m = min(len(x), n - i)
    if m > 0: fx[i:i + m] += x[:m] * g
def ring(f, d, parts, dur): t = np.arange(int(SR * dur)) / SR; return sum(a * np.exp(-t * d * r ** .5) * np.sin(2 * np.pi * f * r * t) for r, a in parts) * np.minimum(1, t * 900)
chime = lambda f: ring(f, 3.0, [(1, 1), (2.76, .3), (5.4, .12)], 2)
def noise(dur, lo, hi):
    m = int(SR * dur); F = np.fft.rfft(R.normal(size=m)); q = np.fft.rfftfreq(m, 1 / SR); F *= np.exp(-((np.log(np.maximum(q, 1)) - np.log((lo * hi) ** .5)) / (np.log(hi / lo) / 2)) ** 2); x = np.fft.irfft(F, m); return x / np.abs(x).max()
def fade(x, a, b): e = np.ones(len(x)); i, j = int(a * SR), int(b * SR); e[:i] = np.linspace(0, 1, i); e[-j:] *= np.linspace(1, 0, j); return x * e
def drop(f): t = np.arange(int(SR * .16)) / SR; return np.sin(2 * np.pi * (f * t + f * 2.2 * t * t)) * np.exp(-t * 32) * np.minimum(1, t * 500)
for s in ("hall", "reveal", "horns", "bhakti", "end"): add(bell(), sh[s][0], .11)
a, b = sh["whisper"]; add(fade(noise(1.6, 1800, 6500), .5, .6), a + 1.2, .02)          # breath of a whisper
a, b = sh["ask"]; add(fade(noise(1.5, 1800, 6500), .4, .6), a + .9, .02)
a, b = sh["kailash"]; add(fade(noise(b - a + .3, 120, 700), .6, .7), a - .1, .06)     # mountain wind
a, b = sh["linga"]
for k in range(8):                                                                       # drops land when the picture shows them landing
    t = k * .55 + .605
    if t < b - a: add(drop(900 + 90 * (k % 3)), a + t, .10)
for s, base, m in (("ear", 880, 7), ("carry", 660, 9), ("give", 784, 9), ("bloom", 523, 8)):
    a, b = sh[s]
    for i in range(m): add(chime(base * 2 ** ([0, 2, 4, 7, 9, 12, 14, 16, 19][i % 9] / 12)), a + (b - a) * (i + .3) / m, .026)
a, b = sh["end"]
for i in range(10): add(fade(noise(.35, 250, 1700), .06, .25), a + .3 + .13 * i, .025)
for s, (a, b) in sh.items():
    if a: add(fade(noise(.36, 250, 1800), .2, .15), a - .2, .026)
mus = tanpura(n) * .1; f = int(1.2 * SR); mus[:f] *= np.linspace(0, 1, f); mus[-f:] *= np.linspace(1, 0, f); env = np.convolve(np.abs(v), np.ones(4800) / 4800, "same"); duck = 1 - .45 * np.clip(env / .08, 0, 1); x = np.clip(v + (mus + fx) * duck, -1, 1)
with wave.open(A[2] + ".tmp", "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32000).astype("<i2").tobytes())
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "wav", "-i", A[2] + ".tmp", "-af", "loudnorm=I=-14:TP=-1.5", "-ar", str(SR), A[2]], check=True)
