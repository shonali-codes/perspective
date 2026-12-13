#!/usr/bin/env python3
"""
Port the 22-path STORY graph from ../../kavasha.html into the Reborn build.

kavasha.html stays the single source of truth: this script reads its data
section (STAGE_META .. OWN_RUNGS, CROWN_META, LIFE_MAX, KEY) with node, and
  * writes story.json   - the graph, verbatim (on-screen text keeps diacritics)
  * writes engine.js + engine.css - the WHOLE v1 engine (every screen and rule), verbatim
                          (loadState/saveState/computeCrowns/...), so Reborn
                          scores runs with the exact same rules and the same
                          localStorage key as kavasha.html
  * updates lines.json  - one TTS line per narrated sentence, ids "s.<node>.<n>",
                          spelled phonetically. Lines you added by hand (any id
                          not starting with "s.") are never touched.

Usage:  python3 port_story.py   then   python3 gen_voice.py   then   python3 build.py
"""
import json, os, re, subprocess, html

HERE = os.path.dirname(os.path.abspath(__file__))
ENGINE = os.path.join(HERE, "..", "..", "kavasha.html")

src = open(ENGINE, encoding="utf-8").read()

def span(start, end):
    a = src.index(start); b = src.index(end, a)
    return src[a:b]

# ---- data section, evaluated by node (template literals and all) ----
data_js = (span("const STAGE_META", "/* ---------------- state")
           + span("const CROWN_META", "/* ---------------- audio")
           + "const LIFE_MAX=" + re.search(r"const LIFE_MAX\s*=\s*(\d+)", src).group(1) + ";\n"
           + re.search(r'const KEY\s*=\s*"[^"]+";', src).group(0) + "\n"
           + "process.stdout.write(JSON.stringify({STAGE_META,STAGE_LESSON,KAVASHAS,STORY,OWN_RUNGS,CROWN_META,LIFE_MAX,KEY}));")
out = subprocess.run(["node", "-e", data_js], capture_output=True, text=True, check=True).stdout
story = json.loads(out)
json.dump(story, open(os.path.join(HERE, "story.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)

# ---- the whole v1 engine, verbatim: every screen, rule, the web, crowns, checkout ----
# Reborn re-skins it and replaces only the title + fork screens with its cinematic scenes.
# Two mechanical edits: the embedded shloka (1.8 MB) is dropped - Reborn has its own
# score - and the final boot() call is left for Reborn to make.
a = src.index("<script>") + len("<script>"); b = src.index("</script>", a)
engine_js = src[a:b]
engine_js = re.sub(r'const AUDIO = \{ shloka:"data:[^"]*" \};', 'const AUDIO = { shloka:"" };', engine_js, count=1)
assert 'shloka:""' in engine_js, "could not strip the shloka"
tail = engine_js.rstrip()
assert tail.endswith("boot();"), "engine no longer ends with boot();"
engine_js = tail[:-len("boot();")] + "/* boot() is called by Reborn */\n"
open(os.path.join(HERE, "engine.js"), "w", encoding="utf-8").write(
    "/* AUTO-COPIED from kavasha.html by port_story.py - do not edit here */\n" + engine_js)
a = src.index("<style>") + len("<style>"); b = src.index("</style>", a)
open(os.path.join(HERE, "engine.css"), "w", encoding="utf-8").write(
    "/* AUTO-COPIED from kavasha.html by port_story.py - do not edit here */\n" + src[a:b])

# ---- narration lines ----
PHONETIC = [
    (r"Apām Napāt", "Ah-paam Nuh-paat"),
    (r"Kavaṣa Ailūṣa", "Kavasha Eye-loosha"),
    (r"Kavaṣa", "Kavasha"),   # Kokoro (en-gb) already says "Kavasha" the way the VO does
    (r"Sarasvatī|Saraswati|Sarasvati", "Saraswathi"),
    (r"Brāhmaṇa", "Brahmana"),
]
def plain(s):
    s = re.sub(r"<[^>]+>", "", s); return html.unescape(s).strip()
def tts(s):
    s = plain(s)
    for a, b in PHONETIC: s = re.sub(a, b, s)
    s = re.sub(r"\s*[—–]\s*", ", ", s)
    s = s.replace("“", "").replace("”", "").replace('"', "")
    s = re.sub(r",\s*([.!?:;])", r"\1", s); s = re.sub(r",\s*,", ",", s)
    s = re.sub(r"\s+", " ", s).strip(" ,")
    return s
SEP = "␞"
def sentences(narr):
    """split into sentences (also right after a closing quote/markup), keep quoted speech together"""
    marked = re.sub(r'([.!?…]["”]?(?:</span>|</em>)?)\s+(?=[A-Z"<“])', r"\1" + SEP, narr.strip())
    parts = [p for p in marked.split(SEP) if p.strip()]
    out, buf = [], ""
    for p in parts:
        buf = (buf + " " + p).strip() if buf else p
        if plain(buf).count('"') % 2 == 0: out.append(buf); buf = ""
    if buf: out.append(buf)
    return out

lines_path = os.path.join(HERE, "lines.json")
lines = json.load(open(lines_path, encoding="utf-8"))
keep = {k: v for k, v in lines.items() if not k.startswith("s.")}
managed = {}
script = {}  # node -> {"narr":[(id, display)], "prompt":(id, display), "ending":[...]}
for nid, n in story["STORY"].items():
    entry = {}
    if n["type"] == "fork":
        entry["narr"] = []
        for i, s in enumerate(sentences(n["narr"])):
            lid = f"s.{nid}.{i}"; managed[lid] = tts(s); entry["narr"].append([lid, s])
        if n.get("prompt"):
            lid = f"s.{nid}.q"; managed[lid] = tts(n["prompt"]); entry["prompt"] = [lid, n["prompt"]]
    else:
        entry["ending"] = []
        for i, s in enumerate(sentences(n["ending"])):
            lid = f"s.{nid}.e{i}"; managed[lid] = tts(s); entry["ending"].append([lid, s])
    script[nid] = entry
json.dump(script, open(os.path.join(HERE, "script.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)

merged = {"_comment": lines.get("_comment", "")}
merged.update({k: v for k, v in keep.items() if k != "_comment"})
merged.update(managed)
json.dump(merged, open(lines_path, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print(f"nodes: {len(story['STORY'])} ({sum(1 for n in story['STORY'].values() if n['type']=='leaf')} verdicts) | "
      f"narrated lines: {len(managed)} | hand lines kept: {len(keep)-1 if '_comment' in keep else len(keep)}")
