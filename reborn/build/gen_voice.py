#!/usr/bin/env python3
"""
Generate synthetic narration for Kavasha Reborn (piper TTS, offline).

Voice: en-us-ryan-high (synthetic, the project's chosen narrator for now).
Reads lines.json (id -> TTS text), writes vo/<id>.mp3 with the project's
standard length_scale + post-processing so every clip matches.

Usage:
  python3 gen_voice.py            # generate missing clips + clips whose text changed
  python3 gen_voice.py --all      # regenerate every clip
  python3 gen_voice.py i7 e2      # generate only these ids

Then run build.py to embed them.

Note: HuggingFace is blocked in the Claude cloud sandbox, but GitHub releases
work, so the voice model is fetched from GitHub on first run.
"""
import json, os, subprocess, sys, tarfile, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
VOICES = os.path.join(HERE, "voices")
MODEL = os.path.join(VOICES, "ryan", "en-us-ryan-high.onnx")
VO_DIR = os.path.join(HERE, "vo")
MODEL_URL = "https://github.com/rhasspy/piper/releases/download/v0.0.2/voice-en-us-ryan-high.tar.gz"

LENGTH_SCALE = "1.12"           # slightly slowed for a measured, mythic read
SENTENCE_SILENCE = "0.25"
FFMPEG_AF = "aecho=0.8:0.88:55:0.25,highpass=f=80,lowpass=f=8500,dynaudnorm=f=200:g=5"

def ensure_model():
    if os.path.exists(MODEL):
        return
    os.makedirs(os.path.join(VOICES, "ryan"), exist_ok=True)
    tgz = os.path.join(VOICES, "ryan.tar.gz")
    print("Fetching voice model from GitHub ...")
    urllib.request.urlretrieve(MODEL_URL, tgz)
    with tarfile.open(tgz) as t:
        t.extractall(os.path.join(VOICES, "ryan"))
    # the tarball may nest; find the onnx and normalize its path
    if not os.path.exists(MODEL):
        for root, _, files in os.walk(os.path.join(VOICES, "ryan")):
            for f in files:
                if f.endswith(".onnx"):
                    os.replace(os.path.join(root, f), MODEL)
                elif f.endswith(".onnx.json"):
                    os.replace(os.path.join(root, f), MODEL + ".json")
    os.remove(tgz)
    print("Model ready:", MODEL)

def gen_one(line_id, text):
    raw = os.path.join(VO_DIR, line_id + ".raw.wav")
    out = os.path.join(VO_DIR, line_id + ".mp3")
    p = subprocess.run(["python3", "-m", "piper", "--model", MODEL,
                        "--length_scale", LENGTH_SCALE,
                        "--sentence_silence", SENTENCE_SILENCE,
                        "--output_file", raw],
                       input=text.encode(), capture_output=True)
    if p.returncode != 0:
        print("  piper failed:", p.stderr.decode()[:200]); return False
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", raw,
                    "-af", FFMPEG_AF,
                    "-codec:a", "libmp3lame", "-b:a", "64k", "-ar", "32000", "-ac", "1", out],
                   check=True)
    os.remove(raw)
    open(os.path.join(VO_DIR, line_id + ".txt"), "w", encoding="utf-8").write(text)
    print("  wrote", os.path.relpath(out, HERE), f"({os.path.getsize(out)//1024} KB)")
    return True

def main():
    os.makedirs(VO_DIR, exist_ok=True)
    lines = {k: v for k, v in json.load(open(os.path.join(HERE, "lines.json"))).items()
             if not k.startswith("_")}
    args = [a for a in sys.argv[1:]]
    regen_all = "--all" in args
    only = [a for a in args if not a.startswith("--")]
    ensure_model()
    ids = only if only else list(lines)
    for lid in ids:
        if lid not in lines:
            print(lid, "- not in lines.json, skipping"); continue
        mp3 = os.path.join(VO_DIR, lid + ".mp3"); txt = os.path.join(VO_DIR, lid + ".txt")
        same_text = (not os.path.exists(txt)) or open(txt, encoding="utf-8").read() == lines[lid]
        if not regen_all and not only and os.path.exists(mp3) and same_text:
            continue   # clip exists and its line text has not changed
        print(lid, ":", lines[lid])
        gen_one(lid, lines[lid])
    print("Done. Now run: python3 build.py")

if __name__ == "__main__":
    main()
