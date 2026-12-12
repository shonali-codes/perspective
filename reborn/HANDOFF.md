# Kavasha Reborn — Hand-off for Claude Code

## What this is
**Kavasha Reborn** is the *visual-storytelling layer* for the Kavasha Ailūṣa
story-game (the Aitareya Brāhmaṇa legend, PERSPECTIVE brand). It turns the
story into a cinematic, game-like experience: full-bleed painted scenes with
ambient motion, voice narration + typing in sync, a composed per-scene music
score, and forks where the choices rise as glowing "thought-bubbles" from
Kavasha's mind.

It is currently a **vertical slice** — one opening sequence + one fork + three
branches — that proves the format. The job now is to roll this presentation
across the full story and swap in Sonali's own narration.

## Two codebases — keep them straight
1. **`kavasha.html`** (already live at
   `shonali-codes.github.io/perspective/kavasha.html`) — the **full engine**:
   22 branching paths, two-axis ownership/cost scoring, the spider-web
   collection, reincarnation clock, crowns, checkout flow. **This logic is the
   "workflow" and must NOT change.**
2. **`kavasha_reborn.html`** (this package) — the **new presentation** proven on
   one fork. The goal is to wrap the Reborn look/sound around the existing
   22-path engine — not to rebuild the engine.

**Merge plan:** port the Reborn presentation (scene art + motion + synced
voice + music + thought-bubble forks) onto each node of the 22-path STORY
graph that lives in `kavasha.html`. The Reborn file is data-driven (see below),
so this is mostly: define a scene object per node, add art + a voice clip per
line, and keep the existing branch/scoring logic underneath.

## Architecture of kavasha_reborn.html
Single self-contained HTML file, no framework. Built by `build/build.py`, which
injects three JSON blobs into an HTML template and forces ASCII output
(so Sanskrit diacritics never mojibake regardless of charset):
- `IMG`  — scene art as base64 data-URIs (from `imgs.json`)
- `INTRO`/`FORK` — the story data model (scene objects)
- `MUS`  — the five music loops as base64 data-URIs (from `build/audio/`)
- voice clips (`build/vo/`) are embedded per line via each line's `vo` field.

### Data model (this is what you extend for 22 paths)
```js
INTRO = [ { art:"cast", mood:"lament", lines:[ {t:"display text", vo:"<dataURI>"} ... ] }, ... ]
FORK  = { art:"exile", mood:"suspense", qvo:"<dataURI>", q:"question<br>line",
          choices:[ { cls:"b-em", mood:"fury", thought:"…", art:"wrath",
                      pay:[ {t:"…", vo:"<dataURI>"} ] }, … ] }
```
- `art` keys map into `IMG` (cast, exile, wrath, veiled, river; throne is in
  reserve, not yet encoded).
- `mood` keys map into `MUS` (lament, suspense, fury, veil, river).
- `t` = on-screen text (keep proper Sanskrit diacritics here).
- `vo` = narration audio; typing auto-paces to the clip length. Empty = silent.

### Runtime pieces (all in the template inside build.py)
- `typeLine()` — types a line, paced to its `vo` clip; music ducks under voice.
- `runIntro()` / `enterFork()` / `choose()` — the flow; **start gate** `#start`
  ("tap to begin") unlocks audio on phones (browsers block autoplay sound).
- `MUSIC` — HTML5 `<audio>` loops, cross-faded per scene, with duck + mute.
- embers canvas + Ken-Burns drift + vignette grade; honors reduced-motion.

## Asset pipeline (regenerate anything from source)
From `build/`:

### Music — `gen_music.py`  (numpy + ffmpeg)
Procedural raga score. Edit the motifs/moods at the bottom, then:
```
python3 gen_music.py          # writes audio/<mood>.mp3
```
Moods: lament (Bhairav), suspense, fury (+tabla), veil, river (Yaman).

### Narration — synthetic voice (piper TTS, offline) — THIS IS THE CHOSEN APPROACH
The project uses a **synthetic voice** (`en-us-ryan-high`). A repeatable
generator is included: `build/gen_voice.py` + `build/lines.json`.

Workflow to add/regenerate narration:
```
pip install piper-tts
cd build
python3 gen_voice.py            # generates only missing clips into vo/
python3 gen_voice.py --all      # regenerate all (e.g. after tuning the voice)
python3 gen_voice.py i7 e2      # just these ids
python3 build.py                # embed into ../kavasha_reborn.html
```
- `lines.json` maps `line-id -> TTS text`. **Add a line here, run `gen_voice.py`,
  then reference `VO['<id>']` in `build.py`'s scene data.**
- Spell Sanskrit **phonetically** in `lines.json` (e.g. "Saraswathi"); keep the
  on-screen `t` in `build.py` in proper diacritics.
- Voice model auto-downloads from GitHub on first run (HuggingFace is blocked in
  the Claude sandbox; GitHub releases work). Tuning knobs are constants at the
  top of `gen_voice.py`: `LENGTH_SCALE` (pace), `FFMPEG_AF` (reverb/warmth).
- To try a different synthetic voice, swap the `MODEL_URL` in `gen_voice.py` for
  another GitHub piper voice and `--all`.

### Scene art — `imgs.json`
Base64 data-URIs keyed by scene. Re-encode from `assets/source-art/` with a
small PIL script (resize width ~1040, JPEG q~80, progressive) and update
`imgs.json`. `throne_reserve.jpg` + `hero_poster.jpg` are not yet wired in.

### Build
```
python3 build.py              # reads imgs.json + audio/ + vo/  ->  ../kavasha_reborn.html
```

## What's done
- Opening sequence (rejection at the Sarasvatī → exile into the desert).
- One fork, three branches (defiance→wrath, approval→veiled, thirst→river).
- Composed music per scene; spoken narration synced to typing; tap-to-begin.
- Published artifact; standalone file ready for GitHub Pages.

## Next steps (suggested order)
1. **Roll across all 22 paths**: port the STORY graph from `kavasha.html` into
   the INTRO/FORK data model; one scene object per node; keep scoring/branch
   logic intact. For each new line: add it to `build/lines.json`, run
   `gen_voice.py`, wire `VO['<id>']` into the scene data.
2. **Generate the remaining scene art** for nodes that lack it; encode into
   `imgs.json`.
4. **Decide integration**: either (a) make `kavasha_reborn.html` the presentation
   front-end that calls the existing engine, or (b) fold the Reborn render layer
   into `kavasha.html`. Keep the 22-path logic unchanged either way.
5. **Deploy**: commit to `shonali-codes/perspective`, test at
   `shonali-codes.github.io/perspective/kavasha-reborn.html`, then swap to
   `kavasha.html` when approved.

## Deploy
```
# in the perspective repo
cp kavasha_reborn.html kavasha-reborn.html
git add kavasha-reborn.html && git commit -m "Kavasha Reborn: visual storytelling layer" && git push
```
GitHub Pages serves it in ~1 min.

## Constraints / preferences to respect
- Keep the existing 22-path workflow and scoring **unchanged**.
- Preserve authentic Sanskrit/diacritics on screen; phonetics only in TTS text.
- Credit **India in Pixels (Ashris Choudhury)** and the **Aitareya Brāhmaṇa**
  in any public post/caption (brand rule).
- Artifact currently at: https://claude.ai/artifact/WS72UUnBbWU6EmHduhJUbE
