#!/usr/bin/env python3
"""
Generate the narration for Kavasha Reborn (Kokoro TTS, offline).

Voice: Kokoro "hm_omega" - a Hindi (Indian) male speaker reading English with
British-English phonemes, i.e. an Indian-English narrator. Other Indian voices
to try: hm_psi (male), hf_alpha, hf_beta (female). Change VOICE and run --all.

Reads lines.json (id -> TTS text), writes vo/<id>.mp3 with the project's
standard post-processing so every clip matches. vo/<id>.txt remembers the text
(and voice), so a clip is re-made whenever its line - or the voice - changes.

Usage:
  pip install kokoro-onnx soundfile
  python3 gen_voice.py            # missing clips + clips whose text/voice changed
  python3 gen_voice.py --all      # regenerate every clip
  python3 gen_voice.py i7 e2      # only these ids
Then run build.py to embed them.

The model is fetched from GitHub releases on first run (HuggingFace is blocked
in the Claude cloud sandbox; GitHub releases work).
"""
import json, os, subprocess, sys, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
VOICES = os.path.join(HERE, "voices", "kokoro")
MODEL, VOICEBIN = os.path.join(VOICES, "kokoro-v1.0.onnx"), os.path.join(VOICES, "voices-v1.0.bin")
BASE = "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/"
VO_DIR = os.path.join(HERE, "vo")

VOICE = "hm_omega"     # Indian male narrator
LANG = "en-gb"         # British-English phonemes sit closest to Indian English
SPEED = 0.92           # slightly slowed for a measured, mythic read
FFMPEG_AF = "aecho=0.8:0.88:55:0.22,highpass=f=70,lowpass=f=9500,dynaudnorm=f=200:g=5"

def ensure_model():
    os.makedirs(VOICES, exist_ok=True)
    for path in (MODEL, VOICEBIN):
        if not os.path.exists(path):
            print("Fetching", os.path.basename(path), "from GitHub ...")
            urllib.request.urlretrieve(BASE + os.path.basename(path), path)

def stamp(text): return f"{VOICE}|{LANG}|{SPEED}|{text}"

def gen_one(tts, line_id, text):
    import soundfile as sf
    raw = os.path.join(VO_DIR, line_id + ".raw.wav"); out = os.path.join(VO_DIR, line_id + ".mp3")
    samples, sr = tts.create(text, voice=VOICE, speed=SPEED, lang=LANG)
    sf.write(raw, samples, sr)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", raw, "-af", FFMPEG_AF,
                    "-codec:a", "libmp3lame", "-b:a", "64k", "-ar", "32000", "-ac", "1", out], check=True)
    os.remove(raw)
    open(os.path.join(VO_DIR, line_id + ".txt"), "w", encoding="utf-8").write(stamp(text))
    print("  wrote", os.path.relpath(out, HERE), f"({os.path.getsize(out)//1024} KB)")

def main():
    os.makedirs(VO_DIR, exist_ok=True)
    lines = {k: v for k, v in json.load(open(os.path.join(HERE, "lines.json"), encoding="utf-8")).items()
             if not k.startswith("_")}
    args = sys.argv[1:]; regen_all = "--all" in args; only = [a for a in args if not a.startswith("--")]
    todo = []
    for lid in (only or list(lines)):
        if lid not in lines: print(lid, "- not in lines.json, skipping"); continue
        mp3 = os.path.join(VO_DIR, lid + ".mp3"); txt = os.path.join(VO_DIR, lid + ".txt")
        fresh = os.path.exists(mp3) and os.path.exists(txt) and open(txt, encoding="utf-8").read() == stamp(lines[lid])
        if regen_all or only or not fresh: todo.append(lid)
    if not todo: print("All clips up to date."); return
    ensure_model()
    from kokoro_onnx import Kokoro
    tts = Kokoro(MODEL, VOICEBIN)
    for lid in todo:
        print(lid, ":", lines[lid]); gen_one(tts, lid, lines[lid])
    print("Done. Now run: python3 build.py")

if __name__ == "__main__":
    main()
