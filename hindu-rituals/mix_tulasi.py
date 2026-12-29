"""python3 mix_tulasi.py <voice.mp3> <out.wav>: voice + tanpura + effects timed to scripts/tulasi-shots.txt"""
import subprocess, sys, wave, numpy as np
from make import SR, bell, tanpura
R = np.random.default_rng(3)
pcm = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", sys.argv[1], "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"], capture_output=True, check=True).stdout
v = np.frombuffer(pcm, np.float32).astype(float); v = v / np.abs(v).max() * .85; n = len(v); fx = np.zeros(n)
sh = {l.split()[0]: tuple(map(float, l.split()[1:])) for l in open("scripts/tulasi-shots.txt") if l[0] != "#"}
def add(x, t, g):
    i = int(t * SR); m = min(len(x), n - i)
    if m > 0: fx[i:i + m] += x[:m] * g
def ring(f, d, parts, dur): t = np.arange(int(SR * dur)) / SR; return sum(a * np.exp(-t * d * r ** .5) * np.sin(2 * np.pi * f * r * t) for r, a in parts) * np.minimum(1, t * 900)
coin = lambda: ring(R.uniform(3000, 5200), 22, [(1, 1), (1.52, .6), (2.33, .4)], .3)
chime = lambda f: ring(f, 3.2, [(1, 1), (2.76, .3), (5.4, .12)], 1.8)
def noise(dur, lo, hi):
    m = int(SR * dur); F = np.fft.rfft(R.normal(size=m)); q = np.fft.rfftfreq(m, 1 / SR); F *= np.exp(-((np.log(np.maximum(q, 1)) - np.log((lo * hi) ** .5)) / (np.log(hi / lo) / 2)) ** 2); x = np.fft.irfft(F, m); return x / np.abs(x).max()
def fade(x, a, b): e = np.ones(len(x)); i, j = int(a * SR), int(b * SR); e[:i] = np.linspace(0, 1, i); e[-j:] *= np.linspace(1, 0, j); return x * e
for s in ("plants", "lakshmi", "vishnu", "crown", "water", "end"): add(bell(), sh[s][0], .11)
def coins(a, b, rate): [add(coin(), a + t, R.uniform(.012, .035)) for t in np.sort(R.uniform(0, b - a, int((b - a) * rate)))]
coins(sh["lakshmi"][0] + .4, sh["lakshmi"][1], 7); coins(sh["gold"][0] + .6, sh["gold"][1], 16); coins(sh["wealth"][0] + .5, sh["wealth"][1] - .2, 24)
for i in range(4): add(chime(660 * 1.125 ** i), sh["four"][0] + .4 + i * .4, .05)
a, b = sh["feet"]; [add(chime(880 * 1.06 ** i), a + (b - a) * (i + .6) / 13, .022) for i in range(11)]
a, b = sh["leaf"]; add(chime(1046), a + 1.45, .1); add(chime(1568), a + 1.5, .05)
for s in ("lamp", "house", "end"): add(fade(noise(.9, 200, 1500), .15, .7), sh[s][0] + .1, .05)                       # lamps catching
a, b = sh["water"]; w = noise(b - a - .6, 500, 5000); lfo = 1 + .35 * np.interp(np.arange(len(w)), np.arange(0, len(w), SR // 25), R.normal(size=len(range(0, len(w), SR // 25)))); add(fade(w * lfo, .25, .4), a + .6, .045)
a, b = sh["splash"]; w = noise(b - a, 500, 6000); add(fade(w, .2, .5), a, .05)
for s, (a, b) in sh.items():                                                                                         # soft whoosh on each cut
    if a: add(fade(noise(.36, 250, 1800), .2, .15), a - .2, .03)
mus = tanpura(n) * .1; f = int(1.5 * SR); mus[:f] *= np.linspace(0, 1, f); mus[-f:] *= np.linspace(1, 0, f)
env = np.convolve(np.abs(v), np.ones(4800) / 4800, "same"); duck = 1 - .45 * np.clip(env / .08, 0, 1)
x = np.clip(v + (mus + fx) * duck, -1, 1)
with wave.open(sys.argv[2] + ".tmp", "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32000).astype("<i2").tobytes())
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "wav", "-i", sys.argv[2] + ".tmp", "-af", "loudnorm=I=-14:TP=-1.5", "-ar", str(SR), sys.argv[2]], check=True)
