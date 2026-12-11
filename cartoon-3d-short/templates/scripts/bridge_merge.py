# Merge the look sandboxes back into the main short folder, by owned files.
# Backs up main first (backup/<name>_<time>/), copies each sandbox's owned files, reports which owned files are
# missing or unchanged. Sandboxes live in src/videos/<name>_<box>/, main in src/videos/<name>/.
# Usage (from the Remotion project root): python scripts/bridge_merge.py [cam,world,mat,char,post] [--name bridge] [--root .]
import os, shutil, time, filecmp
import argparse

OWN = {  # round 2 ownership (round 1: world also owned paint/build, post owned grade)
    "cam": ["story.ts"],
    "world": ["world.ts", "lights.ts", "shade.ts", "grade.ts"],
    "mat": ["paint.ts", "build.ts"],
    "char": ["toon.ts", "cast.ts", "cardshade.ts"],
    "post": ["ink.ts", "Bridge.tsx", "lensblur.ts"],
}
ap = argparse.ArgumentParser(description="Merge look sandboxes (src/videos/<name>_<box>/) into src/videos/<name>/ by owned files.")
ap.add_argument("boxes", nargs="?", default="", help="comma list: cam,world,mat,char,post (default: all)")
ap.add_argument("--name", default="bridge", help="short folder name under src/videos/ (default: bridge)")
ap.add_argument("--root", default=".", help="Remotion project root (default: the current directory)")
args = ap.parse_args()
ROOT = os.path.abspath(args.root)
MAIN = os.path.join(ROOT, "src", "videos", args.name)
if not os.path.isdir(MAIN):
    ap.error(f"not found: {MAIN} (run from the Remotion project root, or pass --root)")
which = [b.strip() for b in args.boxes.split(",") if b.strip()] or list(OWN)
for box in which:
    if box not in OWN:
        ap.error(f"unknown sandbox {box!r} (choose from {', '.join(OWN)})")
bak = os.path.join(ROOT, "backup", time.strftime(f"{args.name}_%Y%m%d_%H%M%S"))
shutil.copytree(MAIN, bak)
print("backup ->", bak)
for box in which:
    src = os.path.join(ROOT, "src", "videos", f"{args.name}_{box}")
    if not os.path.isdir(src):
        print(f"  {box}: no sandbox folder {src} (skipped)")
        continue
    for f in OWN[box]:
        a, b = os.path.join(src, f), os.path.join(MAIN, f)
        if not os.path.exists(a):
            print(f"  {box}: {f} not in sandbox (skipped)")
            continue
        if os.path.exists(b) and filecmp.cmp(a, b, shallow=False):
            print(f"  {box}: {f} unchanged")
            continue
        shutil.copy2(a, b)
        print(f"  {box}: {f} -> main")
