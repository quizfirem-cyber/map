"""Caption chunks and scene timing. Scene lengths come from narration, or an estimate without it."""
import json, re, sys
LEAD, TAIL = 0.25, 0.45
def caps(text, dur, words=None):
    chunks = []
    for part in re.findall(r"[^.,?!]+[.,?!]?", text):
        cur, first = "", len(chunks)
        for w in part.split():
            if cur and len(cur) + len(w) > 30: chunks.append(cur); cur = w
            else: cur = (cur + " " + w).strip()
        if cur and len(cur) < 12 and len(chunks) > first: chunks[-1] += " " + cur  # no one-word leftovers
        elif cur: chunks.append(cur)
    # Exact word timings from the voice when they line up with the text, else by length.
    if words and len(words) == len(text.split()):
        out, k = [], 0
        for c in chunks:
            out.append(dict(text=c.rstrip(".,"), a=LEAD + words[k])); k += len(c.split())
        for x, y in zip(out, out[1:]): x["b"] = y["a"]
        out[0]["a"] = LEAD; out[-1]["b"] = LEAD + dur + TAIL
        return out
    weight = [len(c) + (7 if c[-1] in ".?!" else 3 if c[-1] == "," else 0) for c in chunks]
    t, out = LEAD, []
    for c, w in zip(chunks, weight):
        b = t + dur * w / sum(weight); out.append(dict(text=c.rstrip(".,"), a=t, b=b)); t = b
    out[-1]["b"] += TAIL
    return out
def build(script, hue=0, durs=None, words=None):
    v = json.load(open(script)); t = 0; v["hue"] = hue
    for i, s in enumerate(v["scenes"]):
        d = durs[i] if durs else len(s["text"]) / 13
        s["start"], s["caps"] = t, caps(s["text"], d, words[i] if words else None); t += LEAD + d + TAIL; s["end"] = t
    return v
if __name__ == "__main__":
    json.dump(build(sys.argv[1], int(sys.argv[3])), open(sys.argv[2], "w"), ensure_ascii=False)
