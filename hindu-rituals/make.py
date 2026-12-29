"""python3 make.py scripts/bell.json [...]  ->  out/<id>.mp4   (env VOICE, RATE)"""
import asyncio, json, os, re, subprocess, sys, wave
import certifi
CA = os.environ.get("SSL_CERT_FILE")
if CA: certifi.where = lambda: CA
import edge_tts, numpy as np
from timeline import build, LEAD
SR = 48000
VOICE, RATE = os.environ.get("VOICE", "te-IN-MohanNeural"), os.environ.get("RATE", "+0%")
PROXY = os.environ.get("HTTPS_PROXY")

async def say(text):
    for attempt in range(4):
        try:
            mp3, words = b"", []
            async for c in edge_tts.Communicate(text, VOICE, rate=RATE, boundary="WordBoundary", proxy=PROXY).stream():
                if c["type"] == "audio": mp3 += c["data"]
                elif re.search(r"\w", c["text"]): words.append(c["offset"] / 1e7)
            break
        except Exception:
            if attempt == 3: raise
            await asyncio.sleep(2 ** attempt)
    pcm = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", "-", "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"], input=mp3, capture_output=True, check=True).stdout
    x = np.frombuffer(pcm, np.float32); loud = np.flatnonzero(np.abs(x) > .01)
    a = max(0, loud[0] - SR // 50); b = min(len(x), loud[-1] + SR // 10)
    return x[a:b], [max(0, w - a / SR) for w in words]

def bell(f=520, dur=4.5):
    t = np.arange(int(SR * dur)) / SR
    return sum(a * np.exp(-t * d) * np.sin(2 * np.pi * f * r * t) for r, a, d in
               [(.5, .35, .8), (1, 1, 1), (1.003, .6, 1.1), (2.01, .5, 1.8), (2.98, .35, 2.6), (4.2, .2, 4), (5.4, .12, 6)]) * np.minimum(1, t * 400) / 3

def tanpura(n):
    out = np.zeros(n + SR * 6); t = np.arange(SR * 6) / SR
    for k in range(int(n / SR / .9) + 1):
        f = [98, 130.81, 130.81, 65.41][k % 4]
        note = sum(np.sin(2 * np.pi * f * h * t + h) * np.exp(-t * (.55 + .07 * h)) / h ** .9 * (1 + .5 * np.sin(2 * np.pi * .4 * t + h)) for h in range(1, 13))
        i = int(k * .9 * SR); m = min(len(t), len(out) - i); out[i:i + m] += (note * np.minimum(1, t * 60))[:m]
    return out[:n] / np.abs(out).max()

def main(script, hue):
    voice = asyncio.run(gather(json.load(open(script))["scenes"]))
    v = build(script, hue, [len(x) / SR for x, _ in voice], [w for _, w in voice])
    n = int(v["scenes"][-1]["end"] * SR); mix = np.zeros(n)
    def add(x, at, g):
        i = int(at * SR); m = min(len(x), n - i); mix[i:i + m] += x[:m] * g
    peak = max(np.abs(x).max() for x, _ in voice)
    for s, (x, _) in zip(v["scenes"], voice):
        add(x, s["start"] + LEAD, .85 / peak)
        if s.get("num") or s is v["scenes"][0] or s is v["scenes"][-1]: add(bell(), s["start"], .13)
    mus = tanpura(n) * .13; f = int(1.2 * SR); mus[:f] *= np.linspace(0, 1, f); mus[-f:] *= np.linspace(1, 0, f)
    mix = np.clip(mix + mus, -1, 1); os.makedirs("out", exist_ok=True); base = "out/" + v["id"]
    with wave.open(base + ".raw.wav", "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32000).astype("<i2").tobytes())
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", base + ".raw.wav", "-af", "loudnorm=I=-15:TP=-1.5", "-ar", str(SR), base + ".wav"], check=True)
    json.dump(v, open(base + ".json", "w"), ensure_ascii=False)
    exact = sum(len(w) == len(s["text"].split()) for s, (_, w) in zip(v["scenes"], voice))
    print(v["id"], f"{n/SR:.1f}s, exact caption timing in {exact}/{len(voice)} scenes", flush=True)
    subprocess.run(["node", "render.js", base + ".json", base + ".mp4", base + ".wav"], check=True)

async def gather(scenes): return [await say(s["text"]) for s in scenes]
if __name__ == "__main__":
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    for i, s in enumerate(sys.argv[1:]): main(s, i)
