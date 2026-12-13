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


## Status — Reborn is a skin on v1 (branch `kavasha-reborn`)
**`kavasha.html` (v1) is the single source of truth for content and rules, and is untouched.**
Reborn embeds v1's *entire* engine verbatim (`engine.js` + `engine.css`, extracted by `port_story.py`):
the title, verdict/result screen (ladder, cost, why, trail, challenge, share), the web of paths, stage faces,
crowns, "send me my web", checkout, life clock + veil + reincarnation are all v1's own functions and text.
Reborn changes only the presentation:
- **Fork screens** (`renderFork`) are replaced by the cinematic scene: painting + narration synced to typing +
  scene music + choices rising as thought-bubbles (v1's shuffle, trail and routing are kept).
- **Verdicts**: the ending is narrated over its painting, then v1's own `renderLeaf` shows the result and records
  the path in `kavasha_v4` — so progress is shared with kavasha.html.
- **v1's other screens** are shown as panels over the paintings, re-skinned (Cinzel / Cormorant, no pixel font,
  calm letter-spacing, rounded panels). "The web" / "Send me my web" stay inside Reborn.
- A one-time cinematic prologue (slice lines i0–i4) opens the first run of a visit.
- The embedded shloka is dropped from the engine copy; Reborn's score replaces it (one sound switch drives
  score, narration and v1's ghanti/conch).


### Added on top of v1 (Reborn-only features)
- **Narrated home page**: the legend is told over the paintings when Kavasha opens (cast out → desert → the
  river answers), ending with the invitation to walk one life and then ask "what if I had chosen otherwise?" —
  find all 22. Skip button; "▶ Hear the story" replays it. Lines i0–i4 + h0–h4 in lines.json.
- **Hints** (unlocked by the second crown, retired at 22/22): nothing is shown unasked. A small "✦ Hint" button
  sits in the bottom-left corner; tapping it opens a card that names one hidden Kavasha's height and essence.
  "Walk with the golden thread" makes the right choice glow at every fork until the player reaches it; mid-scene,
  if that Kavasha is still reachable, "Follow the thread from here" lights the thread on the choices on screen.
- **The King's reading** ("What your web says"): on the web and the King crown screen once all 22 are found —
  first instinct, how early ownership came, the first height seen whole, how often known roads were re-walked,
  how the web climbed, how often time ran out. Built only from v1's saved state (found order, attempts, lives).
- **Paintings per moment**: a painting named after a node (`assets/source-art/<node>.jpg`) replaces the shared one
  automatically. Prompts for every fork are in `assets/ART_PROMPTS.md`.
- PERSPECTIVE's home page (`index.html`) now links "Play Kavasha" to `kavasha-reborn.html`.

Pipeline (from `reborn/build/`):
```
python3 port_story.py   # kavasha.html -> engine.js, engine.css, story.json, script.json, lines.json (s.* ids)
python3 gen_voice.py    # Kokoro TTS, Indian-English narrator (hm_omega, en-gb); re-makes changed lines only
python3 gen_music.py    # scene score: tanpura (Karplus-Strong) + raga phrases on sampled instruments
                        #   (FluidR3 GM soundfont: bansuri/flute, sitar, shehnai, strings, choir, harp, taiko)
                        #   needs: apt-get install fluidsynth fluid-soundfont-gm ; pip install pretty_midi
python3 encode_art.py   # only when you add art to ../assets/source-art/ (key = file name)
python3 build.py        # -> ../../kavasha-reborn.html (media as files)   |  --inline : one self-contained file
```
Voice: change `VOICE` in gen_voice.py (`hm_omega`, `hm_psi` = Indian male; `hf_alpha`, `hf_beta` = Indian female)
and run `gen_voice.py --all`. Models come from GitHub releases (HuggingFace is blocked in the sandbox).

Verified headless (Playwright): tap → v1 title → full path → narrated ending → v1 result; "The web" and
"Send me my web" open in-page; all 22 verdicts recorded by v1's renderLeaf; Ascending / Discerning / King fire
as in v1; kavasha.html reads the same progress; veil → reincarnate → LIFE 2; no console errors.

## What was done in the slice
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
