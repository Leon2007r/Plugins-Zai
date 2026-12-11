# One-time setup for the cartoon-3d-short pipeline

Work through this once per machine (per Remotion project for steps 1-3). Everything here happens outside
ZCode's plugin folder: the plugin only supplies guides, template code and helper scripts.

## 0. Folder layout

Two roots per short:

```text
<remotion project>/            Node project (code)
  src/videos/<name>/           the short's source (copied from templates/bridge/)
  public/bridge/kenney/*.glb   optional Kenney CC0 props
  scripts/                     bridge-stills.mjs and friends (copied from templates/scripts/)
<short folder>/                media (one per short)
  voice/voice.wav              narration, 48 kHz WAV
  voice/words.json             word timings, seconds
  audio/                       copied from templates/audio/ (mix.py reads ../voice/voice.wav)
```

## 1. Remotion project

```bash
npm create video@latest <remotion project>   # pick the blank template
cd <remotion project>
npm i three @react-three/fiber @react-three/postprocessing postprocessing @remotion/three
```

Proven combo: remotion 4.0.290, three 0.175, @react-three/fiber 9.1.2, @react-three/postprocessing 3.0.4,
postprocessing 6.37.2. Newer majors may work but expect API drift in the post chain.

Register the composition (`src/Root.tsx`; `TOTAL` comes from `src/videos/<name>/story.ts`):

```tsx
import { Composition, registerRoot } from "remotion";
import { BridgeShort, BRIDGE_FRAMES } from "./videos/bridge/Bridge";

const Root = () => (
  <Composition id="BridgeShort" component={BridgeShort} durationInFrames={BRIDGE_FRAMES} fps={30} width={1080} height={1920} />
);
registerRoot(Root);
```

`templates/sandbox_index_example.tsx` shows the sandbox-entry pattern used by the look-match loop.

## 2. Kenney props (optional but recommended)

The world builds without them — trees, bushes, hedges and flowers beds are drawn procedurally — but the
street furniture is made of Kenney CC0 models, and without the GLBs those props silently vanish
(`build.ts` skips missing kit entries).

1. Download **nature-kit** and **fantasy-town-kit** from kenney.nl (CC0, no attribution required).
2. In each download, use the glTF/GLB variant folder (per-model `.glb` files).
3. Copy the models the code loads into `<remotion project>/public/bridge/kenney/`, named exactly
   (`world.ts` loads `bridge/kenney/<name>.glb`; rename files whose names differ, e.g. underscores):

   - Needed as models: `lantern`, `cart`, `stall-red`, `stall-green`, `stall-bench`, `windmill`,
     `canoe`, `lily_large`, `grass_large`, `grass`, `flower_redA`, `flower_yellowA`, `flower_purpleA`
   - Loaded but also drawn procedurally (GLBs optional): `tree_oak`, `tree_default`, `tree_detailed`,
     `tree_fat`, `tree-high-round`, `tree`, `tree_cone`, `plant_bushLarge`, `plant_bushDetailed`,
     `plant_bush`, `hedge`, `banner-red`, `banner-green` (banners render as painted cloth regardless)

## 3. Voice

- `voice/voice.wav`: 48 kHz WAV (mono or stereo). Any TTS or a recording works; the mix only applies gain.
- `voice/words.json`: word timestamps in seconds, one entry per word:
  `{"w": "Seventy-four", "s": 0.12, "e": 0.51}`, ... Generate with any speech-to-text that exports word
  times, then hand-fix. Every camera move, effect and sound event is timed to this file — it is the
  single source of timing truth for the whole short.

## 4. Python + ffmpeg

- Python 3.10+ with `pip install numpy scipy pillow` (the audio DSP and the QA helpers use nothing else).
- ffmpeg + ffprobe on PATH (Windows: the gyan.dev full build, or `winget install ffmpeg`).

## 5. Browser + GPU for rendering

`scripts/bridge-stills.mjs` renders through Chromium:

- Pass `--browser "C:/Program Files/Google/Chrome/Application/chrome.exe"` (or an Edge path such as
  `"C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe"`), or omit the flag and let Remotion
  find/download a browser.
- `--gl angle` (default) uses the GPU; on machines with flaky WebGL drivers use `--gl swangle` (slow but
  deterministic).
- `--tmp <big drive>/remotion-tmp` keeps the ~1.3 GB per-bundle copies of `public/` off the system drive.
  The same values can come from env: `REMOTION_BROWSER`, `REMOTION_GL`, `REMOTION_TMP` (plus
  `BRIDGE_ENTRY` / `BRIDGE_COMP` for entry and composition id).

## 6. Smoke test (all four should succeed)

```bash
# a) one still (from the Remotion project; ~40 s bundle + a few seconds)
node scripts/bridge-stills.mjs out/smoke/x_ 100 0.5
# b) shot table from story.ts
python scripts/bridge_shots.py src/videos/bridge/story.ts --out out/bridge/shots.json
# c) side-by-side sheet against a bundled reference frame
python scripts/sbs_sheet.py out/smoke/sbs.jpg --ours out/smoke/x_100.jpg --ref <plugin>/skills/cartoon-3d-short/references/frames/short01_0060.jpg
# d) full sound mix on a scratch short folder (after copying templates/audio/ and putting any
#    48 kHz voice.wav + words.json in voice/)
python audio/mix.py
```

Expected: a) `out/smoke/x_100.jpg` (1080x1920 at scale 0.5 → 540x960); b) a `shots.json` listing the
shots; c) a two-row JPEG; d) `audio/mix.wav` + three stems, `cues.md`, and a log ending with
`done in ... s` at -15.0 LUFS integrated.

## 7. Disk hygiene

Remotion never deletes `remotion-webpack-bundle-*` and `puppeteer_dev_chrome_profile-*` folders it creates
in the temp dir. When nothing is rendering, delete them (each bundle is as big as `public/`).
