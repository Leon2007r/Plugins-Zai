# Writes shots.json (shot frame ranges, crossfade windows, flash, planned cuts and kicks) from story.ts for
# scripts/short_qa.py.
# Usage: python scripts/bridge_shots.py [story.ts] [--out shots.json]   (defaults: src/videos/bridge/story.ts -> out/bridge/shots.json)
# Reads the bridge story.ts layout: SHOTS entries `{ id: N, a: A, b: B,` (b may be TOTAL), an `XFADE = {...}` table,
# `FLASH_AT = N`, camera keys `{ f: N, cut: true` and `const KICKS = [[<seconds | SNAP|DROP0|DROP1>, gain], ...]`.
# A story without flashes, crossfades or kicks simply leaves them out of shots.json.
import json, os, re
import argparse

ap = argparse.ArgumentParser(description="Shot ranges, crossfades, flash and planned cuts/kicks from story.ts for short_qa.py.")
ap.add_argument("story", nargs="?", default=os.path.join("src", "videos", "bridge", "story.ts"))
ap.add_argument("--out", default=os.path.join("out", "bridge", "shots.json"))
args = ap.parse_args()
src = open(args.story, encoding="utf-8").read()
total = re.search(r"TOTAL = (\d+)", src)
if total is None and re.search(r"\{ id: \d+, a: \d+, b: TOTAL,", src):
    ap.error("a shot ends at TOTAL but story.ts has no `TOTAL = N`")
shots = [{"id": int(i), "a": int(a), "b": int(b) if b != "TOTAL" else int(total.group(1))}
         for i, a, b in re.findall(r"\{ id: (\d+), a: (\d+), b: (\w+),", src)]
xf = re.search(r"XFADE[^=]*= \{([^}]*)\}", src)
xf = {int(k): int(v) for k, v in re.findall(r"(\d+): (\d+)", xf.group(1))} if xf else {}
flash = re.search(r"FLASH_AT = (\d+)", src)
flash_at = int(flash.group(1)) if flash else None
xfade = [[s["a"] - xf[s["id"]] // 2, s["a"] + xf[s["id"]] // 2] for s in shots if s["id"] in xf]
# planned hard cuts inside shots, and 7-frame flip kicks (SNAP / DROP1 / hammer blows)
cuts = [[int(f), int(f)] for f in re.findall(r"\{ f: (\d+), cut: true", src)]
consts = {k: float(v) for k, v in re.findall(r"(SNAP|DROP0|DROP1) = ([\d.]+)", src)}
kicks = []
m = re.search(r"const KICKS[^=]*= \[(.*?)\];", src)
if m:
    for t0, _ in re.findall(r"\[([\w.]+), ([\d.]+)\]", m.group(1)):
        f0 = round((consts[t0] if t0 in consts else float(t0)) * 30)
        kicks.append([f0, f0 + 8])
meta = {"shots": shots, "xfade": xfade}
if flash_at is not None:
    meta["flash"] = [flash_at, flash_at + 4]
meta["planned"] = cuts + kicks
os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
with open(args.out, "w") as fh:
    json.dump(meta, fh, indent=1)
if not shots:
    print(f"warning: no `{{ id: N, a: A, b: B,` shots found in {args.story}")
print(len(shots), "shots", xfade, flash_at, "cuts", [c[0] for c in cuts], "kicks", kicks)
