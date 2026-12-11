---
name: cartoon-3d-short
description: Make a ~55-70 s vertical cartoon story short in the "2D characters in a colourful 3D world" style (flat bean-head cartoon cards with ink outlines, painted 3D town/world with black ink lines, saturated sky, depth-of-field backgrounds, gliding cameras, voice narration, synthesized SFX + march-style music), rendered with three.js inside Remotion on the user's PC. Use whenever the user asks for an animated/cartoon short or vertical video "like the bridge video", "in that cartoon 3D style", a history/science story short with cartoon characters in 3D, mentions Remotion cartoon shorts, or says "use the cartoon short skill".
---

# Cartoon 3D story short (three.js + Remotion)

Adapted for ZCode from the MIT-licensed `claude-animated-shorts` skill by Mr omi. Proven example:
**The Bridge That Fell for a Song** — an original 67 s short about the 1831 Broughton bridge and 74
soldiers marching in step.

Understand this before planning anything: `templates/bridge/` is not a generator, it is the finished
bridge short itself. Every number in `templates/bridge/story.ts` (shots, camera keys, bounce physics)
and `templates/audio/timeline.py` is the bridge story. A new short is made by copying the template into
the Remotion project and **re-storying** it: new script, new `SHOTS`/`CAMS`/`DOF`, new town layout, new
sound cues. The look lives in the shared modules and stays.

## Reference material rules (non-negotiable)

`references/` is a style study of a privately studied YouTube channel: `STYLE_BIBLE.md`, `reports/*.md`,
`frames/`, `sheets/`.

- Those frames and sheets are private study material. Never upload, publish or send them anywhere.
- Never copy their scripts, characters or shots. Story, characters and voice are always OUR OWN.
  Use the references for the look only.
- Never say the channel's name in a voice-over or description.

## House-style defaults (apply unless the user overrides)

- No captions or labels burned into the video. English only.
- Voice: one steady tone, fast and continuous (~3.7 words/s).
- Jokes are researched real facts.
- Standard mix: music +3 dB, SFX -6 dB, voice untouched, master -15 LUFS.
- Final export 2K vertical: 1440x2560 (`--scale 1.3333`).
- Save after every step; verify every check yourself.
- Once the user approves the script, carry the short through to the final render without re-asking.

## Requirements

First time on a machine (or a new Remotion project)? Follow `references/SETUP.md` first: it walks through
the Remotion project with its npm deps, the optional Kenney CC0 props, the voice/word-timings format,
Python/ffmpeg, and a smoke test. Short version:

- A Remotion project with `@remotion/three`, `three`, `@react-three/fiber`, `@react-three/postprocessing`,
  `postprocessing` (proven combo: Remotion 4.0.290, three 0.175, fiber 9.1.2, postprocessing 6.37.2).
- Python 3 with `numpy`, `scipy`, `Pillow`; ffmpeg/ffprobe on PATH.
- Two folders per short: the **Remotion project** (code: `src/videos/<name>/`) and a **short folder**
  (media: `<short folder>/voice/voice.wav` + `voice/words.json`, `<short folder>/audio/` copied from
  `templates/audio/`). `audio/mix.py` reads `../voice/voice.wav` relative to itself.
- Optional Kenney CC0 GLB props in the Remotion project's `public/bridge/kenney/` (see SETUP.md: the world
  renders without them, but lanterns, carts, stalls, windmill, canoes, lilies and flowers are those models).
- A Chrome/Edge executable or let Remotion download a headless shell; big-drive temp folder for bundles.

## Pipeline

1. **Topic and facts.** Pick one surprising true story with a physical cause and effect (it should be
   visual), plus a simple everyday analogy that explains it. Write the facts with their source at the top
   of `SCRIPT.md` (format: `templates/SCRIPT_example.md`).
2. **Script** (~3.7 words/s, 55-70 s). Beat formula:
   - **Hook:** the absurd fact in one line ("Seventy-four soldiers knocked down an iron bridge just by
     walking across it.").
   - **Setting:** year, place, pride, 1-2 lines.
   - **Action:** escalation over three or four beats, each a little bigger.
   - **Snap:** the moment it breaks.
   - **Deadpan double line:** "Luckily ... / Unluckily ...".
   - **Explanation:** one physics idea through an everyday analogy (the kid on a swing).
   - **Consequence:** the rule it created.
   - **Callback twist:** the ending. Ends on the last word; no intro, no logo, no outro.
   - Never describe on screen what the viewer already sees.
3. **Voice.** Record or generate `voice.wav` (48 kHz), then make its word timings `words.json`
   (any speech-to-text with word timestamps; entries `{"w": word, "s": start, "e": end}` in seconds).
   Put them in `<short folder>/voice/`. Hand-fix the word timings: every visual and every sound is timed
   to `words.json`.
4. **Shot plan.** Copy `templates/bridge/` to `src/videos/<name>/` in the Remotion project, register a
   composition next to `BridgeShort` in `src/Root.tsx` (1080x1920, 30 fps, `durationInFrames = TOTAL`),
   then re-story it (see the checklist below):
   - `SHOTS`: id, a/b frames, light day/golden, crowd mode, `tau` story time.
   - `XFADE`: crossfades at place/time changes. `FLASH_AT`: a white flash after the hook.
   - `CAMS`: per-shot keys `{f, dur?, cut?, s: f => {pos, look, fov, roll}}`.
   - `KICKS`: impact flip-shakes. `DOF`/`dofAt`: lens blur per beat. `FOREGROUND`: near framing props.
   - Every visual reaction lands 0-3 frames before its word.
5. **World.**
   - `lights.ts`: LIGHTS plus the LOOK sky/river/cloud palette per light.
   - `shade.ts`: two-tone shading and `untone()`.
   - `build.ts`: town, houses and Kenney CC0 kit props, recoloured, with sight-line culling of anything
     blocking a camera.
   - `paint.ts`: HD Canvas2D painted textures with seams painted in as dark tints.
   - `world.ts`: sky shader, fog = horizon colour, river, per-frame posing, sun frozen per shot and
     camera-relative.
6. **Characters.**
   - `toon.ts`: the Canvas2D `Pen` drawing API, 600x1000 design canvas, soles at y = 975, bean heads,
     stick limbs, plum variable-width outline, face library.
   - `cast.ts`: camera-facing billboards, crowds, effect cards, blinks, walk cycles. All billboards go on
     the `NOINK` layer.
   - `cardshade.ts`: cards lit by the scene light, no emissive.
7. **Post** (`Bridge.tsx` + `ink.ts` + `lensblur.ts` + `grade.ts`). Composer order: ink → lens pre →
   lens main → bloom → NEUTRAL tone map → grade (MSAA 4). Every pixel parameter scales with output
   height / 1920.
8. **Sound.** Mirror the picture first: edit `<short folder>/audio/timeline.py` (shots, story-time tau,
   footfalls, impacts) to match the new `story.ts`, then re-story `sfx.py` (cue list), `music.py`
   (sections + score) and `mix.py` (section table, dips). Run `python audio/mix.py` from the short
   folder: it synthesizes SFX + score, ducks music under the voice, masters to -15 LUFS and writes
   `mix.wav`, stems and `cues.md`. Lock the picture's time constants before this; any later picture
   timing change means re-running the sound.
9. **Look checks.** Render stills (from the Remotion project):
   `node scripts/bridge-stills.mjs out/<name>/x_ 100,400 0.5 --comp BridgeShort --tmp <big drive>/remotion-tmp`
   (add `--entry src/sandboxes/<n>/index.tsx` for a sandbox copy; the script ships in `templates/scripts/`,
   copy it to the project's `scripts/`). Make side-by-sides against reference frames with
   `python scripts/sbs_sheet.py out.jpg --ours ... --ref ...`. Verify with fresh eyes: 1-3 images, a
   ≤200-word verdict with numbered fixes (a reviewer subagent, or review against `references/frames/`
   yourself).
10. **Final render.**
    - `npx remotion render src/index.ts <Comp> out/<name>/video.mp4 --codec h264 --crf 16 --scale 1.3333`
    - Mux with `-map 0:v:0 -map 1:a:0` (Remotion writes a silent audio track).
    - QA: `python scripts/bridge_shots.py src/videos/<name>/story.ts --out out/<name>/shots.json` then
      `python scripts/short_qa.py final.mp4 out/<name>/qa out/<name>/shots.json` — every frame checked for
      black, white, frozen and pop frames, plus loudness and contact sheets. Fix anything it finds.
11. **Deliver.** Give the user the final mp4 path, keep `SCRIPT.md`, the shot notes and `cues.md` with it.

## Re-storying checklist (template file → what changes per short)

| File | What is bridge-specific and must be rewritten |
|---|---|
| `bridge/story.ts` | `SHOTS`, `XFADE`, `FLASH_AT`, all `S*` framings + `CAMS`, `KICKS`, `DOF`, `FOREGROUND`, story physics (`front`, `amp`, `dropU`, ...) |
| `bridge/build.ts` | town layout: houses, quay/park props, hills |
| `bridge/cast.ts` | roles, outfits, crowd modes, effect cards |
| `bridge/world.ts` | shot-specific posing (`SUN_SHOT`, smoke, water placement) |
| `audio/timeline.py` | mirror of the new story.ts: `SHOTS`, `SNAP`/drop events, `COLUMN_CAM`, pushes/hits |
| `audio/sfx.py` | the whole cue list (beds, impacts, foley) |
| `audio/music.py` | `SECTIONS`, theme, chord map, instrumentation |
| `audio/mix.py` | `MUSIC_TARGET`, `DIPS`, `REPORT` section table |

`toon.ts`, `ink.ts`, `lensblur.ts`, `grade.ts`, `lights.ts`, `shade.ts`, `paint.ts`, `cardshade.ts`
carry the look: reuse them as-is.

## Final look values (bridge after 4 verifier rounds; all in `templates/bridge/`)

Start every new short from `templates/bridge/` (copy to `src/videos/<name>/`): the look lives in these
values, the story lives in story.ts / build.ts layout / cast.ts roles.

- **Light presets** (`lights.ts`, sun camera-relative and frozen per shot):
  - day: az 75 / el 48, lit [1.58,1.5,1.33], shade [.30,.29,.36], lift [.05,.06,.11] (cool tint ONLY in
    shade), sky top #3e7fd2 → horizon #b8d0ec, fog = horizon, 25→300 m, uSat 1.08, ~15 % blue haze past 60 m.
  - golden: az 6 / el 7 (backlit low sun), key toward #FFB36B ×1.5, violet-blue shade (facade ≈ #444380),
    sky #ffc47c → #8a6f8a, peach fog only past 50 m, sun disc #ffcf9e + bloom, contact blobs + real card
    shadows.
- **Albedos** (`paint.ts`/`build.ts`): muted brick / cream / ochre / terracotta houses with plinth,
  cornice, sills, hoods, door step, chimney + pot, heights 7 / 8.4 / 9.8 m; warm grey/beige stone
  (saturation −35 %); ochre wood deck with near-black seams; iron dark and desaturated. Never lemon, never
  lavender lit faces.
- **Ink** (`ink.ts`): #030303, 5.1 px near (6 m) → 3.3 px far (90 m) at 1080x1920, creases ×0.8 from 35°,
  depth jumps from 1 %, fog tint 0.3 only far; character cards on layer `NOINK` (they carry their own plum ink).
- **Lens** (`lensblur.ts` + `dofAt` in story.ts): cInf px at 1080: hook/river CU 15-16, close-ups 12-14,
  MS 10-12, park 7, golden sway 5, wides/aerials 0. Focus on the eyes of the front row.
- **Post** (`Bridge.tsx`): ink → lens pre → lens main → bloom (thr 1.0, int .5, 6 levels, radius .6) →
  NEUTRAL tone map → grade; MSAA 4. Film grain exists but is OFF (the reference measures no grain; it
  quadruples the file size).
- **Characters** (`toon.ts`/`cast.ts`/`cardshade.ts`): bean heads h/w .94, plum ink #241726, eyes .26 W
  apart, no blush, 14 expressions; adults 3.5 head-heights; walk bob 5 %, lean 1-7°, planted 0.8 m stride;
  blinks 0.5-2.3 s; tight contact shadow ~.5 under the feet + sun-direction tail by day; golden rim inner
  only (never an offset outer copy).
- **Camera** (`story.ts`): cuts on big jumps, smootherstep glides 18-40 f, every hold creeps (no static
  hold ≥4 f), flip kicks decaying over 7 f on impacts, 4-4.6° rolls, foreground props (`FOREGROUND`) in
  ~1/3 of shots.

## Look targets (measured from the reference; see references/reports/)

- **Ink:** world lines ~3 px at 1080 wide, near-black #0b0a0c, nearly constant with distance.
  Silhouettes, depth jumps and normal creases only. No line on wall/floor joins or the horizon. Character
  cards are never outlined by the world ink. Character ink: dark plum #201628-#2f1d28, thicker on the
  bottom/shadow side.
- **Colour:** day median luma ~.57. Non-ink p5 ~.23 (no crushed blacks). Lit chroma C* p90 ~55. Day sky
  top ~#5e93d9, horizon 1.28x brighter. Golden: peach horizon #ffd08a, violet-blue shadows (never brown),
  backlit sun.
- **Depth:** DOF on about 1/3 of screen time (CU, MS, inserts), cInf 10-16 px at 1080, focus on the eyes.
  Establishing and wide shots stay sharp. Fog = horizon colour, 25→420 m day, 20→360 m golden. Bloom only
  on HDR emissives: threshold 1.0.
- **Camera:** hard cuts on big jumps. Everything else is a smootherstep glide of 18-40 f, peak ≤ 25 px/f
  at 720p. Every hold pushes in 0.15-0.35 %/f, with 0.6 %/f on punch words. Rolls of 4-5°. No hand-held
  float. Impact shakes flip sign every frame and decay over 7 f.
- **Characters:** about 3.5 head-heights tall, legs 1.4 HH. Stick limbs about 0.055 of head width, ink-dot
  hands. Bean head (h/w ~0.93, narrower chin, pointier crown). No blush or eye highlights. Faces at
  brightness ~.93. Walk bob 3-7 %, lean 1-7°, planted feet. Blinks every 0.5-2.3 s, lasting 4 f.

## Look-match loop (how the bridge look was reached; reuse for any "make it look like X" pass)

1. **Measure the reference first.** One analysis agent per topic (motion, depth, textures, characters,
   lighting, outlines, grade), each writing numbers, not adjectives, to `references/reports/<topic>.md`.
   Shared brief: `references/reports/CONTEXT.md`. Reports are the source of truth for every agent after.
2. **Sandboxes, one owner per file.** Copy the project folder to `src/videos/<name>_{cam,world,mat,char,post}`
   with entries `src/sandboxes/<n>/index.tsx` (same component, only the import path changed — pattern:
   `templates/sandbox_index_example.tsx`). Ownership used for the bridge:
   - cam: story.ts (camera keys, cuts, kicks, DOF table, foreground props)
   - world: world.ts, lights.ts, shade.ts, grade.ts (sun, sky, fog, river, colour, grade)
   - mat: paint.ts, build.ts (painted textures, buildings, props)
   - char: toon.ts, cast.ts, cardshade.ts (character drawing, posing, card lighting, fx cards)
   - post: ink.ts, Bridge.tsx, lensblur.ts (outline pass, composer, lens blur, bloom)
   Agents only edit their own files in their own sandbox and render stills with
   `node scripts/bridge-stills.mjs out/<name>/<n>/x_ <frames> 0.5 --entry src/sandboxes/<n>/index.tsx`.
3. **Merge** with `python scripts/bridge_merge.py [cam,world,mat,char,post] --name <name>` (backs main up
   to `backup/<name>_<time>/`, copies owned files only). Then `npx tsc --noEmit` (filter to the project
   folder), then **re-sync every sandbox from main** before the next round.
4. **Verify** with a fresh reviewer: side-by-side sheets
   (`python scripts/sbs_sheet.py out.jpg --ours a b --ref r1 r2`), score each area out of 10 (colour day /
   golden, lighting, ink, textures, characters, depth, composition) plus a numbered fix list with frame
   numbers. Map each fix to the file owner and resume that owner's agent with its context intact.
   Bridge scores: round 1 5/3/4/5/4/7/4/6 → round 2 5/4/5/6/4/7/6/6 → round 3 7/5-6/6/5-6/7/6-7/6-7.
5. Contracts between owners live in exported constants (e.g. `NOINK` layer from ink.ts, `dofAt`/
   `FOREGROUND` from story.ts, `LIGHTS`/`LOOK` from lights.ts). Changing a contract means telling every
   owner that reads it.

## Gotchas

- Kenney nature-kit materials are teal: recolour them by material name in build.ts.
- Cameras end up inside houses: the sight-line culler in build.ts/world.ts removes anything blocking any
  camera ray.
- Ink in the same merged effect pass as DOF gets overwritten. Ink must be its own pass before the blur.
- Pixel-sized post parameters must scale with resolution: stills are at 0.5, the final at 1.333. R3F
  clamps dpr to ≥ 1, so `--scale 0.5` stills still render a 1080x1920 buffer.
- **Disk:** every Remotion bundle copies `public/` (~1.3 GB when the Kenney GLBs are in) into
  `<temp>/remotion-webpack-bundle-*` and never deletes it. Always render with `--tmp <big drive>/remotion-tmp`
  (or `REMOTION_TMP`), and when a project is finished and nothing is rendering, delete its
  `remotion-webpack-bundle-*` and `puppeteer_dev_chrome_profile-*` folders there.
- In JS strings write `"<drive>/remotion-tmp"`, never `"<drive>\remotion-tmp"` (`\r` becomes a carriage return).
- Remotion writes a silent audio track: mux with `-map 0:v:0 -map 1:a:0`.
- Scratch `.ts` files inside `out/` break `tsc`: name them `.txt`.
- 2K renders run ~4 fps (≈10 min for 67 s). Stills at 0.5 take 3-8 s each after a ~40 s bundle.
- Film grain at 2.5 % made the 2K file 910 MB instead of ~250 MB and will turn to mush on YouTube; the
  reference has none. Keep it off.
- Subagents that verify stills: if one cannot write files, have it reply with a ≤150-word verdict and save
  it yourself to `out/<name>/<n>/REPORT.md`.

## Readability traps the verifier caught (check every new prop/shot for these)

- **A swing drawn as one rope that disappears behind the kid reads as a HANGING.** Always two ropes to a
  wide plank with the kid between them (`swingKid` in toon.ts), and a frame whose legs clear the arc
  (A-frame at each end).
- Props or flotsam closer than ~2 m to a lens become huge cut-off blobs at the frame edge. When a camera
  moves, re-check every prop near its new position.
- A foreground bush cut by the frame edge reads as a "green ball"; a foreground prop must be recognisable
  or gone.
- Flags: red + yellow star/diamond reads as Vietnam's. Use a period-correct flag.
- Painted signs lit by a side sun go grey-blue and unreadable: give the sign face an unlit material.
- Golden rim light done as an offset outer copy turns every hat into a picture frame: inner rim only,
  head/torso only.
- Balcony/railing rails at chest height through characters: put the lens ~2.5 m up so rails cross legs,
  not torsos.
- Flat holds read as freezes in QA (frozen span ≥12 f): every hold needs a creeping push-in.
