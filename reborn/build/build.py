# -*- coding: utf-8 -*-
"""
Kavasha Reborn - build.

Reborn is a new SKIN on the v1 game, not a new game. The page embeds v1's whole
engine (engine.js / engine.css, copied verbatim from ../../kavasha.html by
port_story.py): every rule, the result screens, the web, stage faces, crowns,
"send me my web" and checkout are v1's own code and text. Reborn only
  * restyles those screens (fonts, panels, buttons) over the painted scenes, and
  * replaces v1's fork screen (and the run's opening) with its cinematic scene:
    painting + Indian-English narration synced to typing + scene music + forks that
    rise as thought-bubbles; each verdict's ending is narrated before v1's result shows.

  python3 port_story.py      # pull the engine + story text from ../../kavasha.html
  python3 gen_voice.py       # narrate new/changed lines -> vo/
  python3 gen_music.py       # (only to recompose) scene score -> audio/
  python3 build.py           # -> ../../kavasha-reborn.html (media as files, for GitHub Pages)
  python3 build.py --inline  # -> one self-contained file (data URIs), e.g. for an artifact preview
"""
import base64, json, os, re, sys, html as H

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))          # repo root (where the page is served)
INLINE = "--inline" in sys.argv
OUT = os.path.join(ROOT, "kavasha-reborn.html") if not INLINE else os.path.join(HERE, "kavasha-reborn.inline.html")
def P(*a): return os.path.join(HERE, *a)

imgs   = json.load(open(P("imgs.json")))
story  = json.load(open(P("story.json"), encoding="utf-8"))
script = json.load(open(P("script.json"), encoding="utf-8"))
engine_js  = open(P("engine.js"), encoding="utf-8").read()
engine_css = open(P("engine.css"), encoding="utf-8").read()
STORY = story["STORY"]

# ------------------------------------------------------------------ media
used_img, used_vo = set(), set()
def img(key):
    if key not in imgs: raise SystemExit(f"art '{key}' missing from imgs.json")
    used_img.add(key); return key
def vo(lid):
    if not os.path.exists(P("vo", lid + ".mp3")): raise SystemExit(f"voice clip vo/{lid}.mp3 missing - run gen_voice.py")
    used_vo.add(lid); return lid
def durl(path, mime):
    return "data:%s;base64,%s" % (mime, base64.b64encode(open(path, "rb").read()).decode())
import hashlib
def rel(path):  # URL relative to the page at the repo root, fingerprinted so phones/CDNs never mix old and new files
    h = hashlib.sha1(open(path, "rb").read()).hexdigest()[:10]
    return os.path.relpath(path, ROOT).replace(os.sep, "/") + "?v=" + h

# ------------------------------------------------------------------ presentation layer
# per node: (painting, music mood). Moods: lament, suspense, fury, veil, river.  (story + rules live in v1)
PRESENT = {
  "fork1":("cast","suspense"),
  "f_accept":("begged","lament"), "b_freeze":("resigned","lament"), "b_fawn":("circle","lament"),
  "f_resist":("refusal","fury"), "b_fight":("rage","fury"), "b_flight":("hidden","veil"), "b_strike":("march","fury"),
  "f_win":("throne","fury"), "b_vengeful":("throne","fury"), "b_merciful":("throne","veil"), "b_humbled":("fallen","lament"),
  "f_unite":("exile","suspense"), "b_tyrant":("throne","fury"), "b_coll":("exile","suspense"), "rk_lenders":("rage","suspense"),
  "b_hunters":("river","river"), "f_return":("free","river"),
  "f_source":("exile","suspense"), "b_bypass":("split","veil"), "b_straight":("river","river"), "f_awe":("river","river"),
  "rk_freeze":("circle","lament"), "rk_fawn":("exile","lament"), "rk_fight":("rage","suspense"),
  "rk_flight":("hidden","veil"), "rk_bypass":("split","veil"),
  # verdicts
  "freeze":("resigned","lament"), "vengeful":("throne","fury"), "bitter_rubble":("fallen","lament"),
  "tyrant":("throne","fury"), "hunted_own":("rage","fury"), "fight":("rage","fury"), "bypass":("split","veil"),
  "fawn":("circle","lament"), "flight":("hidden","veil"), "merciful":("throne","veil"),
  "straight":("river","river"), "stay":("free","river"), "humbled":("river","river"),
  "lc_freeze":("free","river"), "lc_fawn":("river","river"), "lc_fight":("free","river"),
  "lc_flight":("river","river"), "lc_bypass":("free","river"),
  "coll_vanish":("cosmos","river"), "coll_home":("free","river"), "hunters":("river","river"),
  "hunted_penitent":("fallen","lament"),
}
# Cinematic direction per painting: f = where Kavasha's eyes go (x, y as fractions of the picture);
# fire = a light source that flickers; fx = living details: embers, dust, shimmer (water), glow (the divine).
ART_FX = {
  "cast":     {"f": [.56, .30], "path": [[.45, .22], [.58, .30], [.22, .45], [.60, .70]], "fire": [.60, .74], "fx": ["embers"]},
  "exile":    {"f": [.30, .42], "path": [[.55, .55], [.30, .42], [.60, .30]], "fire": [.24, .47], "fx": ["dust"]},
  "begged":   {"f": [.33, .55], "path": [[.45, .35], [.33, .55], [.55, .62]], "fire": [.64, .55], "fx": ["dust", "embers"]},
  "resigned": {"f": [.47, .62], "path": [[.60, .35], [.47, .62]], "fire": [.73, .40], "fx": ["dust"]},
  "circle":   {"f": [.40, .40], "path": [[.55, .30], [.40, .40], [.62, .62]], "fire": [.64, .63], "fx": ["embers"]},
  "fallen":   {"f": [.38, .55], "path": [[.50, .25], [.38, .55], [.55, .72]], "fx": ["dust"]},
  "refusal": {"f": [.42, .38], "path": [[.70, .45], [.42, .38]], "fire": [.82, .70], "fx": ["embers"]},
  "rage":     {"f": [.52, .24], "path": [[.50, .45], [.52, .24], [.82, .66]], "fire": [.85, .66], "fx": ["embers"]},
  "wrath":    {"f": [.50, .27], "fx": ["embers"]},
  "hidden":   {"f": [.45, .36], "path": [[.50, .20], [.45, .36], [.70, .40]], "fire": [.13, .22], "fx": ["dust"]},
  "veiled":   {"f": [.50, .36], "fx": ["dust"]},
  "throne":   {"f": [.62, .28], "path": [[.50, .70], [.62, .28], [.20, .30]], "fire": [.37, .26], "fx": ["embers"]},
  "victory": {"f": [.55, .22], "path": [[.40, .55], [.55, .22], [.12, .38]], "fire": [.60, .73], "fx": ["embers"]},
  "march": {"f": [.70, .53], "path": [[.40, .20], [.70, .53]], "fx": ["dust"]},
  "lenders": {"f": [.48, .33], "path": [[.50, .20], [.48, .33]], "fire": [.65, .38], "fx": ["dust", "embers"]},
  "following": {"f": [.18, .38], "path": [[.65, .30], [.18, .38]], "fx": ["shimmer", "dust"]},
  "forbidden": {"f": [.20, .42], "path": [[.75, .30], [.20, .42]], "fire": [.78, .34], "fx": ["shimmer"]},
  "staffs": {"f": [.40, .37], "path": [[.50, .20], [.40, .37]], "fire": [.88, .70], "fx": ["embers"]},
  "theboy": {"f": [.30, .25], "path": [[.30, .25], [.72, .58]], "fire": [.55, .70], "fx": ["embers"]},
  "recognition": {"f": [.45, .33], "path": [[.50, .15], [.45, .33], [.75, .32]], "fire": [.07, .37], "fx": ["embers"]},
  "crack": {"f": [.65, .28], "path": [[.35, .30], [.65, .28], [.62, .42]], "fire": [.25, .38], "fx": ["glow"]},
  "worship": {"f": [.75, .30], "path": [[.75, .30], [.20, .30]], "fire": [.45, .62], "fx": ["embers", "glow"]},
  "split":    {"f": [.50, .28], "path": [[.30, .45], [.70, .45], [.50, .28]], "fx": ["glow"]},
  "river":    {"f": [.40, .45], "path": [[.60, .25], [.40, .45], [.70, .70]], "fx": ["shimmer", "glow"]},
  "free":     {"f": [.40, .38], "path": [[.70, .45], [.40, .38]], "fx": ["shimmer", "glow"]},
  "cosmos":   {"f": [.50, .14], "fx": ["glow"]},
}
# v1's own screens (title, web, stage faces, crowns, meet/checkout): painting + mood behind them
SCREENS = {"title": ("cast", "lament"), "web": ("cosmos", "veil"), "stage": ("cosmos", "veil"),
           "crown": ("cosmos", "river"), "meet": ("cosmos", "veil")}
# new paintings that each serve a group of related fork moments (assets/ART_PROMPTS.md). A group only takes
# effect once its painting exists in assets/source-art/<key>.jpg; until then the scenes keep the art above.
ART_GROUPS = {
  "victory":   ["f_win", "b_vengeful", "b_tyrant"],
  "march":     ["b_strike", "f_unite", "b_coll"],
  "lenders":   ["rk_lenders"],
  "following": ["b_hunters", "f_awe"],
  "worship":   ["f_return"],
  "staffs":    ["b_fight", "rk_fight"],
  "recognition": ["b_flight", "rk_flight"],
  "crack":     ["b_bypass", "rk_bypass"],
  "theboy":    ["b_fawn", "rk_freeze", "rk_fawn"],
  "forbidden": ["f_source"],
  "refusal":   ["f_resist"],
}
DEFAULT_FORK, DEFAULT_LEAF = ("exile","suspense"), ("cosmos","river")
GLOW = {"fury":"b-em", "veil":"b-veil", "river":"b-ri", "lament":"b-la", "suspense":"b-la"}

# the home page, narrated: the legend over the paintings, then the invitation to find every path
HOME = [
  {"art":img("cast"), "mood":"lament", "lines":[
    {"t":"On the banks of the Sarasvatī, the seers sat around their sacred fire.", "vo":vo("o0")},
    {"t":"Among them sat a boy — Kavaṣa Ailūṣa. Thirsty. Hoping.", "vo":vo("o1")},
    {"t":"“A slave-woman's son,” they said. “A gambler. No Brahmin. We will not eat with you.”", "vo":vo("o2"), "cls":"accuse"}]},
  {"art":img("exile"), "mood":"lament", "lines":[
    {"t":"And they drove him into the desert, so that thirst would take him —", "vo":vo("o3")},
    {"t":"and he would never drink the Sarasvatī's water again.", "vo":vo("o4")}]},
  {"art":img("river"), "mood":"river", "lines":[
    {"t":"Alone, dying of thirst, he did not beg. He did not curse.", "vo":vo("o5")},
    {"t":"He turned inward. And there, he saw a hymn — a hymn to the Waters.", "vo":vo("o6")},
    {"t":"And the Sarasvatī left her course, and ran across the desert to find him.", "vo":vo("o7")},
    {"t":"She circled him, and the dry sand turned green around his knees.", "vo":vo("o8")}]},
  {"art":img("cosmos"), "mood":"veil", "lines":[
    {"t":"But every other path he could have taken from that moment still waits in the sand.", "vo":vo("h2")},
    {"t":"You are Kavasha. Walk one life — then come back, and ask: what if I had chosen otherwise?", "vo":vo("h3")},
    {"t":"Twenty-two Kavashas live in this web. Find them all — and discover which of them is you.", "vo":vo("h4")}]},
]

def display(s):
    cls = "accuse" if 'class="accuse"' in s else ""
    return H.unescape(re.sub(r"<[^>]+>", "", s)).strip(), cls
def beats(items, max_lines=3, max_chars=250):
    out, cur, n = [], [], 0
    for it in items:
        if cur and (len(cur) >= max_lines or n + len(it["t"]) > max_chars):
            out.append(cur); cur, n = [], 0
        cur.append(it); n += len(it["t"])
    if cur: out.append(cur)
    return out

SCENES = {}
for nid, n in STORY.items():
    art, mood = PRESENT.get(nid, DEFAULT_FORK if n["type"] == "fork" else DEFAULT_LEAF)
    for key, nodes in ART_GROUPS.items():   # one new painting can serve several related moments
        if nid in nodes and key in imgs: art = key
    if nid in imgs: art = nid          # a painting named after the node (assets/source-art/<node>.jpg) wins automatically
    sc = script[nid]
    if n["type"] == "fork":
        lines = [dict(zip(("t", "cls"), display(s)), vo=vo(lid)) for lid, s in sc["narr"]]
        q = {"t": display(sc["prompt"][1])[0], "vo": vo(sc["prompt"][0])} if "prompt" in sc else None
        glow = []
        for c in n["choices"]:
            dest = STORY[c["to"]]
            dmood = PRESENT.get(c["to"], DEFAULT_FORK if dest["type"] == "fork" else DEFAULT_LEAF)[1]
            glow.append("b-cont" if c.get("silent") else GLOW.get(dmood, "b-la"))
        SCENES[nid] = {"art": img(art), "mood": mood, "beats": beats(lines), "q": q, "glow": glow}
    else:
        lines = [{"t": display(s)[0], "vo": vo(lid), "cls": ""} for lid, s in sc["ending"]]
        SCENES[nid] = {"art": img(art), "mood": mood, "beats": beats(lines, 2)}
for k, (a, m) in SCREENS.items(): img(a)

MOODS = ["lament", "suspense", "fury", "veil", "river"]
if INLINE:
    IMG = {k: imgs[k] for k in sorted(used_img)}
    VO  = {k: durl(P("vo", k + ".mp3"), "audio/mpeg") for k in sorted(used_vo)}
    MUS = {m: durl(P("audio", m + ".mp3"), "audio/mpeg") for m in MOODS}
else:
    media = os.path.join(ROOT, "reborn", "media", "img"); os.makedirs(media, exist_ok=True)
    IMG = {}
    for k in sorted(used_img):
        f = os.path.join(media, k + ".jpg")
        data = base64.b64decode(imgs[k].split(",", 1)[1])
        if not os.path.exists(f) or open(f, "rb").read() != data: open(f, "wb").write(data)
        IMG[k] = rel(f)
    VO  = {k: rel(P("vo", k + ".mp3")) for k in sorted(used_vo)}
    MUS = {m: rel(P("audio", m + ".mp3")) for m in MOODS}

TMPL = r'''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>Kavasha Reborn</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Cinzel:wght@500;600;700&family=Cormorant+Garamond:ital,wght@0,400;0,500;0,600;1,400;1,500;1,600&family=EB+Garamond:ital,wght@0,400;0,500;1,400&family=Tiro+Devanagari+Sanskrit:ital@0;1&display=swap">
<style>
/* ===== v1 styles, verbatim (kavasha.html) ===== */
__ENGINECSS__
/* ===== Reborn skin ===== */
:root{--void:#0b0705;--bone:#f3ead6;--river:#79cdc3;--mute:#b9a98f;--ink:#e8b863}
html,body{height:auto;min-height:100%}
body{background:var(--void)}
body::after{display:none}                                   /* v1 scanlines off */
body.cine{overflow:hidden}
#stage{position:fixed;inset:0;overflow:hidden;background:var(--void);z-index:0}
.art{position:absolute;inset:-6%;background-size:cover;background-position:center 42%;opacity:0;transition:opacity 1.6s ease;will-change:transform,opacity}
.art.show{opacity:1}
@keyframes kb{0%{transform:scale(1.04) translate(0,0)}100%{transform:scale(1.14) translate(-1.5%,-2%)}}
.art.live{animation:none}
/* one artist: a shared grade over every painting */
.art{filter:saturate(.88) contrast(1.06) brightness(.99) sepia(.09)}
#cam{position:absolute;inset:0;will-change:transform}
body.cine #cam{animation:breathe 9s ease-in-out infinite alternate}
@keyframes breathe{0%{transform:translate(-.35%,.25%) rotate(-.10deg)}100%{transform:translate(.35%,-.25%) rotate(.10deg)}}
#tone{position:absolute;inset:0;pointer-events:none;mix-blend-mode:soft-light;
  background:radial-gradient(120% 90% at 50% 35%, rgba(255,190,120,.22), rgba(70,20,10,.35) 70%, rgba(20,6,4,.5))}
#flicker{position:absolute;inset:0;pointer-events:none;mix-blend-mode:screen;opacity:0;
  background:radial-gradient(circle at var(--fx,50%) var(--fy,60%), rgba(255,150,70,.42), rgba(255,110,40,.12) 22%, transparent 42%)}
#grain{position:absolute;inset:-20%;pointer-events:none;opacity:.10;mix-blend-mode:overlay;animation:grain 1.2s steps(6) infinite}
@keyframes grain{0%{transform:translate(0,0)}20%{transform:translate(-3%,2%)}40%{transform:translate(2%,-3%)}60%{transform:translate(-2%,-1%)}80%{transform:translate(3%,3%)}100%{transform:translate(0,0)}}
/* eyelids: you blink between the moments of your life */
.lid{position:fixed;left:0;right:0;height:0;background:#050302;z-index:36;pointer-events:none;transition:height .3s cubic-bezier(.6,0,.4,1)}
#lidT{top:0;border-radius:0 0 50% 50%/0 0 22% 22%} #lidB{bottom:0;border-radius:50% 50% 0 0/22% 22% 0 0}
body.blink .lid{height:52%;transition:height .26s cubic-bezier(.7,0,.6,1)}
#grade{position:absolute;inset:0;pointer-events:none;
  background:radial-gradient(130% 90% at 50% 34%, transparent 0 44%, rgba(11,7,5,.55) 78%, rgba(11,7,5,.92) 100%),
    linear-gradient(to bottom, rgba(11,7,5,.34) 0%, transparent 22% 50%, rgba(11,7,5,.78) 86%, rgba(11,7,5,.96) 100%);
  transition:background 1.2s ease}
#grade.inward{background:radial-gradient(120% 80% at 50% 40%, transparent 0 24%, rgba(11,7,5,.70) 66%, rgba(11,7,5,.95) 100%),
    linear-gradient(to bottom, rgba(11,7,5,.55), rgba(11,7,5,.55))}
#grade.panel{background:linear-gradient(to bottom, rgba(11,7,5,.80), rgba(11,7,5,.88) 40%, rgba(11,7,5,.94))}
#embers{position:absolute;inset:0;pointer-events:none;mix-blend-mode:screen;opacity:.95}
.hud{position:fixed;left:max(16px,env(safe-area-inset-left,0px));top:max(14px,env(safe-area-inset-top,0px));z-index:30;
  font-family:"Cinzel",serif;font-size:13px;letter-spacing:.12em;color:var(--ink);opacity:.75;text-shadow:0 1px 6px #000;line-height:1.5;cursor:pointer}
.hud .meta{display:block;font-size:11px;letter-spacing:.06em;opacity:.85}
.sound{position:fixed;right:max(14px,env(safe-area-inset-right,0px));top:max(12px,env(safe-area-inset-top,0px));z-index:31;
  width:40px;height:40px;border-radius:50%;border:1px solid rgba(232,184,99,.28);background:rgba(11,7,5,.45);color:var(--ink);
  font-size:16px;cursor:pointer;opacity:.65;display:grid;place-items:center;backdrop-filter:blur(3px);transition:opacity .3s,transform .3s}
.sound:hover{opacity:1;transform:scale(1.06)}
body:not(.cine) .hud{display:none}
#scenelabel{position:fixed;left:0;right:0;top:calc(66px + env(safe-area-inset-top,0px));z-index:19;text-align:center;
  font-family:"Cinzel",serif;font-size:14px;letter-spacing:.18em;color:var(--ink);opacity:0;transition:opacity 1s ease;
  text-shadow:0 1px 8px #000;pointer-events:none}
#scenelabel.in{opacity:.85}
#caption{position:fixed;left:0;right:0;bottom:0;z-index:20;
  padding:0 max(22px,env(safe-area-inset-left,0px)) calc(48px + env(safe-area-inset-bottom,0px));
  display:flex;flex-direction:column;align-items:center;text-align:center;transition:opacity .8s ease}
#lines{max-width:40ch;width:100%;display:grid;align-items:end}
#lines .ln{grid-area:1/1}
.ln.out{opacity:0 !important;transform:translateY(-10px) !important;filter:blur(5px) !important;transition:opacity .7s ease,transform .7s ease,filter .7s ease}
.ln{font-family:"Cormorant Garamond",Georgia,serif;font-size:clamp(20px,5.2vw,30px);line-height:1.44;font-weight:500;min-height:1.2em;color:var(--bone);
  text-shadow:0 2px 18px rgba(0,0,0,.95),0 0 2px rgba(0,0,0,.9);opacity:0;transform:translateY(8px);filter:blur(4px);margin:.1em 0;
  transition:opacity .6s ease, transform .6s ease, filter .6s ease}
.ln.in{opacity:1;transform:none;filter:none}
.ln.q{font-style:italic;color:var(--ink);font-size:clamp(21px,5.6vw,32px)}
.ln.accuse{font-style:italic;color:#ff9a63}
.ln.cursor::after{content:"\0020\2009";border-right:2px solid var(--ink);animation:blink 1s steps(1) infinite;margin-left:1px}
@keyframes blink{50%{border-color:transparent}}
#fork{position:fixed;inset:0;z-index:22;display:none;flex-direction:column;align-items:center;justify-content:flex-end;
  padding:0 16px calc(30px + env(safe-area-inset-bottom,0px));pointer-events:none}
#fork.on{display:flex}
#qwrap{position:absolute;top:12%;left:50%;transform:translateX(-50%);width:min(34ch,90%);text-align:center;opacity:0;transition:opacity 1.4s ease .2s}
#qwrap.in{opacity:1}
#qwrap .role{font-family:"Cinzel",serif;font-size:12px;letter-spacing:.2em;color:var(--river);opacity:.85;margin-bottom:.7em}
#qtext{font-family:"Cormorant Garamond",serif;font-style:italic;font-weight:500;font-size:clamp(20px,5.4vw,30px);color:var(--bone);text-shadow:0 2px 20px #000,0 0 3px #000}
#bubbles{display:flex;flex-direction:column;align-items:center;gap:clamp(10px,2.2vh,20px);width:100%;max-width:560px;pointer-events:auto;
  max-height:calc(100vh - 230px);max-height:calc(100dvh - 230px);overflow-y:auto;padding:4px 0 6px}
.bub{position:relative;width:min(88%,470px);padding:16px 22px;border-radius:40px/44px;cursor:pointer;font-family:"Cormorant Garamond",serif;font-style:italic;
  font-size:clamp(16px,4.2vw,21px);line-height:1.34;text-align:center;color:var(--bone);flex:none;
  background:radial-gradient(130% 160% at 50% 18%, rgba(40,26,16,.62), rgba(14,9,6,.52));border:1px solid rgba(232,184,99,.28);
  box-shadow:0 0 0 1px rgba(0,0,0,.3) inset, 0 10px 40px rgba(0,0,0,.5), 0 0 34px -6px var(--glow,rgba(232,184,99,.4));
  backdrop-filter:blur(7px) saturate(1.1);-webkit-backdrop-filter:blur(7px) saturate(1.1);opacity:0;
  transform:translateY(60px) scale(.82);transition:box-shadow .4s, border-color .4s, transform .45s;text-shadow:0 1px 10px #000}
.bub::after{content:"";position:absolute;left:50%;bottom:-11px;width:9px;height:9px;border-radius:50%;transform:translateX(-50%);
  background:var(--glow,rgba(232,184,99,.5));box-shadow:0 14px 0 -3px var(--glow,rgba(232,184,99,.4));opacity:.7}
.bub.rise{animation:rise .9s cubic-bezier(.2,.8,.25,1) forwards, bob 5.5s ease-in-out infinite}
@keyframes rise{to{opacity:1;transform:translateY(0) scale(1)}}
@keyframes bob{0%,100%{margin-top:0}50%{margin-top:-7px}}
.bub:hover{border-color:var(--glow,var(--ink));box-shadow:0 10px 40px rgba(0,0,0,.5), 0 0 60px -6px var(--glow,var(--ink));transform:translateY(-3px) scale(1.03)}
.bub.chosen{animation:chosen 1.1s ease forwards}
@keyframes chosen{40%{transform:scale(1.08);box-shadow:0 0 90px -4px var(--glow,var(--ink))}100%{transform:scale(1.5);opacity:0;filter:blur(8px)}}
.bub.gone{animation:gone .7s ease forwards}
@keyframes gone{to{opacity:0;transform:translateY(50px) scale(.7);filter:blur(6px)}}
.b-em{--glow:rgba(255,122,51,.55)} .b-veil{--glow:rgba(150,120,150,.42)} .b-ri{--glow:rgba(121,205,195,.5)} .b-la{--glow:rgba(232,184,99,.42)}
.bub.b-cont{font-style:normal;font-family:"Cinzel",serif;font-size:14px;letter-spacing:.08em;color:var(--ink);--glow:rgba(232,184,99,.35);border-radius:999px;width:auto;max-width:88%}
.bub.b-cont::after{display:none}

/* ---- v1 screens, re-skinned: no pixel font, calm spacing, panels over the painting ---- */
#panel{position:relative;z-index:24}
body.cine #panel{display:none}
#panel .wrap{padding-top:calc(16px + env(safe-area-inset-top,0px))}
#panel .topbar{font-family:"Cinzel",serif;font-size:13px;letter-spacing:.06em;padding:8px 2px 18px}
#panel .lifelabel{font-family:"Cinzel",serif;font-size:12px;letter-spacing:.06em}
#panel .hero{border:1px solid rgba(217,164,65,.55);border-radius:14px;box-shadow:0 18px 50px rgba(0,0,0,.55);
  background:radial-gradient(130% 100% at 50% 44%, rgba(42,19,64,.82) 0%, rgba(20,10,38,.82) 46%, rgba(7,4,14,.9) 100%)}
#panel .title{font-family:"Cinzel",serif;font-weight:700;font-size:clamp(34px,10vw,48px);letter-spacing:.14em;line-height:1.15;text-shadow:0 2px 24px rgba(240,180,80,.45)}
#panel .subtitle{font-family:"Cinzel",serif;font-size:12px;letter-spacing:.24em}
#panel .narr,#panel .ending,#panel .why p{font-family:"Cormorant Garamond",serif;font-size:20px;line-height:1.55}
#panel h2.scene{font-size:16px;letter-spacing:.14em}
#panel .leafcard{border:1px solid rgba(217,164,65,.6);border-radius:14px;box-shadow:0 18px 50px rgba(0,0,0,.55);
  background:linear-gradient(180deg,rgba(39,21,17,.86),rgba(24,12,9,.9));padding:26px 20px}
#panel .portrait{border:1px solid var(--gold);border-radius:50%;box-shadow:0 0 0 6px rgba(20,10,8,.6),0 0 30px rgba(240,140,60,.25)}
#panel .portrait.owned{border-color:var(--teal);box-shadow:0 0 0 6px rgba(20,10,8,.6),0 0 30px rgba(110,210,222,.35)}
#panel .vtitle{font-family:"Cinzel",serif;font-weight:700;font-size:clamp(19px,5.4vw,24px);letter-spacing:.08em;line-height:1.35;text-shadow:0 2px 18px rgba(0,0,0,.6)}
#panel .ending{font-style:italic;text-align:center}
#panel .mlabel,#panel .costtext,#panel .why h4,#panel .trail .th,#panel .block h4,#panel .mlab,#panel .crownban,#panel .roleplay{
  font-family:"Cinzel",serif;font-size:12.5px;letter-spacing:.07em;line-height:1.5}
#panel .why h4,#panel .block h4{font-size:14px}
#panel .rung{font-family:"Cinzel",serif;font-size:12.5px;letter-spacing:.04em;border:1px solid rgba(58,28,20,.9);border-radius:8px;background:rgba(25,13,10,.75)}
#panel .rung .dot{border-radius:50%}
#panel .rung.on{color:#1a0c07;background:linear-gradient(180deg,var(--gold-bright),var(--gold));border-color:var(--gold-bright);box-shadow:0 0 18px rgba(240,180,80,.35)}
#panel .rung.on.owned{background:linear-gradient(180deg,var(--teal-bright),var(--teal));border-color:var(--teal-bright);box-shadow:0 0 18px rgba(110,210,222,.4)}
#panel .topbar{padding-right:52px}                           /* room for the sound button */
#panel [style*="Press Start"]{font-family:"Cinzel",serif !important;font-size:12px !important;letter-spacing:.05em !important;line-height:1.6 !important}
#panel .costbar{border:1px solid rgba(58,28,20,.9);border-radius:99px;overflow:hidden;background:rgba(25,13,10,.75)}
#panel .trail li{font-family:"Cormorant Garamond",serif;font-size:18px}
#panel .block{border:1px solid rgba(217,164,65,.28);border-radius:12px;background:rgba(14,7,5,.55)}
#panel .cta{font-family:"Cinzel",serif;font-weight:600;font-size:13px;letter-spacing:.06em;border-radius:999px;padding:13px 20px;
  box-shadow:0 6px 22px -8px rgba(240,180,80,.8)}
#panel .cta.ghost{box-shadow:none;border-width:1px}
#panel .cta.teal{box-shadow:0 6px 22px -8px rgba(110,210,222,.8)}
#panel .legend{font-family:"Cinzel",serif;font-size:11px;letter-spacing:.04em}
#panel .note,#panel .credit{font-size:15px}
#panel textarea,#panel select,#panel #m-qty{border-radius:8px;border-width:1px}
#veil .veil-reinc .r-line{font-family:"Cormorant Garamond",serif;font-style:italic;font-size:26px}
#veil .cta{font-family:"Cinzel",serif;font-weight:600;font-size:13px;letter-spacing:.06em;border-radius:999px;padding:13px 20px}

/* the hymn, floating */
#hymn{position:fixed;left:0;right:0;top:20%;z-index:21;text-align:center;pointer-events:none;opacity:0;padding:0 18px}
#hymn .sa{font-family:"Tiro Devanagari Sanskrit",serif;font-size:clamp(24px,6.6vw,38px);line-height:1.6;color:#ffe2a0;
  text-shadow:0 0 18px rgba(255,200,110,.85),0 0 42px rgba(255,170,80,.45),0 2px 8px #000}
#hymn .sa span{display:inline-block;opacity:0;filter:blur(6px);transform:translateY(14px);transition:opacity 1.2s ease,filter 1.2s ease,transform 1.6s ease}
#hymn .sa span.on{opacity:1;filter:blur(0);transform:none}
#hymn .tr{font-family:"Cormorant Garamond",serif;font-style:italic;font-size:clamp(14px,3.8vw,18px);color:#f3ead6;opacity:.8;margin-top:.6em;text-shadow:0 1px 8px #000}
#hymn .src{font-family:"Cinzel",serif;font-size:11px;letter-spacing:.12em;color:#e8b863;opacity:.7;margin-top:.5em}
#hymn.on{animation:hymnfloat 13s ease-in-out forwards}
@keyframes hymnfloat{0%{opacity:0;transform:translateY(30px)}12%{opacity:1}80%{opacity:1}100%{opacity:0;transform:translateY(-60px)}}
/* leaving a panel for a scene: a slow fade, not a cut */
#panel{transition:opacity .9s ease}
#panel.leaving{opacity:0}
#panel .wrap{animation:panelin .9s ease both}
@keyframes panelin{from{opacity:0;transform:translateY(10px)}to{opacity:1;transform:none}}
/* 1.1.0: tap-to-move-on hint, the life line, small rewards */
#taphint{position:fixed;left:0;right:0;bottom:calc(22px + env(safe-area-inset-bottom,0px));z-index:31;text-align:center;pointer-events:none;
  font-family:"Cinzel",serif;font-size:11px;letter-spacing:.2em;color:var(--ink);opacity:0;transition:opacity .6s;text-shadow:0 1px 8px #000}
#taphint.on{opacity:.6;animation:tapbreath 2.6s ease-in-out infinite}
@keyframes tapbreath{0%,100%{opacity:.35}50%{opacity:.7}}
#veil.closing .veil-web{animation:webclose 2.6s ease-in-out infinite;transform-origin:50% 46%}
@keyframes webclose{0%,100%{transform:scale(1.06)}50%{transform:scale(1)}}
#lifetip{position:fixed;left:50%;top:calc(9px + env(safe-area-inset-top,0px));transform:translateX(-50%);width:min(40vw,210px);z-index:46;pointer-events:none;
  text-align:center;font-family:"Cormorant Garamond",serif;font-style:italic;font-size:13px;line-height:1.25;color:var(--bone);text-shadow:0 1px 8px #000,0 0 2px #000;
  opacity:0;transition:opacity .8s}
#lifetip.on{opacity:.95}
#lines .ln.seen{font-style:italic;opacity:.8}
#panel .topbar .count.pulse, #app .topbar .count.pulse{animation:countpulse 1.4s ease-in-out 3}
@keyframes countpulse{0%,100%{text-shadow:none}50%{text-shadow:0 0 14px #6fd0de,0 0 4px #6fd0de;color:#bff3f8}}
@media (prefers-reduced-motion:reduce){#taphint.on,#veil.closing .veil-web{animation:none}}
/* skip (home narration) */
#skip{position:fixed;right:max(16px,env(safe-area-inset-right,0px));bottom:calc(16px + env(safe-area-inset-bottom,0px));z-index:32;display:none;
  font-family:"Cinzel",serif;font-size:13px;letter-spacing:.1em;color:var(--ink);background:rgba(11,7,5,.55);border:1px solid rgba(232,184,99,.4);
  border-radius:999px;padding:10px 18px;cursor:pointer;backdrop-filter:blur(3px)}
body.cine #skip.on{display:block}
/* hint: a corner button, opened only by the player */
#againbtn{position:fixed;right:max(16px,env(safe-area-inset-right,0px));bottom:calc(16px + env(safe-area-inset-bottom,0px));z-index:33;display:none;
  font-family:"Cinzel",serif;font-size:12px;letter-spacing:.1em;color:var(--bone);background:rgba(11,7,5,.6);border:1px solid rgba(243,234,214,.35);
  border-radius:999px;padding:9px 15px;cursor:pointer;backdrop-filter:blur(3px)}
#againbtn.on{display:block}
body:not(.cine) #againbtn{display:none}
#panel .cta.resume{background:linear-gradient(180deg,#6fd0de,#3f9fb0);color:#06201f}
#panel .wipe{display:block;margin:18px auto 0;background:none;border:none;color:var(--muted);font-family:"Cinzel",serif;font-size:12px;letter-spacing:.06em;cursor:pointer;text-decoration:underline}
#panel .wipe.armed{color:#ff9a63}
#hintbtn{position:fixed;left:max(16px,env(safe-area-inset-left,0px));bottom:calc(16px + env(safe-area-inset-bottom,0px));z-index:33;display:none;
  font-family:"Cinzel",serif;font-size:12px;letter-spacing:.12em;color:#f3cf72;background:rgba(11,7,5,.6);border:1px solid rgba(243,207,114,.55);
  border-radius:999px;padding:9px 15px;cursor:pointer;backdrop-filter:blur(3px);box-shadow:0 0 18px -6px rgba(243,207,114,.7)}
#hintbtn.on{display:block}
body.hintable #fork{padding-bottom:calc(74px + env(safe-area-inset-bottom,0px))}
body.hintable #caption{padding-bottom:calc(70px + env(safe-area-inset-bottom,0px))}
#hintsheet{position:fixed;inset:0;z-index:60;display:none;align-items:center;justify-content:center;padding:20px;background:rgba(5,3,2,.6);backdrop-filter:blur(3px)}
#hintsheet.on{display:flex}
#hintsheet .card{position:relative;max-width:440px;width:100%;border:1px solid rgba(243,207,114,.7);border-radius:16px;padding:22px 20px 20px;
  background:linear-gradient(180deg,rgba(60,40,12,.95),rgba(20,10,6,.97));box-shadow:0 20px 60px rgba(0,0,0,.6);color:var(--bone);text-align:left}
#hintsheet h4{font-family:"Cinzel",serif;font-size:14px;letter-spacing:.08em;color:#f3cf72;margin:0 0 10px}
#hintsheet .lead,#hintsheet .note{font-family:"Cormorant Garamond",serif;font-size:17px;line-height:1.5;color:var(--mute);margin:0 0 12px}
#hintsheet .reveal{font-family:"Cormorant Garamond",serif;font-size:20px;line-height:1.5;margin:6px 0 6px}
#hintsheet .reveal b{font-family:"Cinzel",serif;font-size:14px;letter-spacing:.06em}
#hintsheet .x{position:absolute;top:10px;right:12px;background:none;border:none;color:var(--mute);font-size:18px;cursor:pointer}
#hintsheet .hb{font-family:"Cinzel",serif;font-weight:600;font-size:13px;letter-spacing:.06em;border:none;border-radius:999px;padding:12px 18px;margin:8px 8px 0 0;
  cursor:pointer;color:#1a0c07;background:linear-gradient(180deg,#f3cf72,#d9a441)}
#hintsheet .hb.teal{background:linear-gradient(180deg,#6fd0de,#3f9fb0);color:#06201f}
/* golden thread (hint) */
.bub.thread{--glow:rgba(243,207,114,.95);border-color:rgba(243,207,114,.9);animation:rise .9s cubic-bezier(.2,.8,.25,1) forwards, threadglow 2.4s ease-in-out infinite}
.bub.thread::before{content:"✦ the thread";position:absolute;top:-1.15em;left:50%;transform:translateX(-50%);font-family:"Cinzel",serif;font-style:normal;
  font-size:11px;letter-spacing:.14em;color:#f3cf72;text-shadow:0 1px 8px #000;white-space:nowrap}
@keyframes threadglow{0%,100%{box-shadow:0 0 0 1px rgba(0,0,0,.3) inset,0 0 26px -4px rgba(243,207,114,.7)}50%{box-shadow:0 0 0 1px rgba(0,0,0,.3) inset,0 0 60px 2px rgba(243,207,114,.95)}}
.hud .thr{display:block;font-size:11px;color:#f3cf72;letter-spacing:.08em}
#panel .hint{border:1px solid rgba(243,207,114,.7);background:linear-gradient(180deg,rgba(60,40,12,.55),rgba(20,10,6,.7))}
#panel .hint .reveal{font-family:"Cormorant Garamond",serif;font-size:19px;line-height:1.5;margin:10px 0 4px}
#panel .hint .reveal b{font-family:"Cinzel",serif;font-size:14px;letter-spacing:.06em;color:var(--gold-bright)}
#panel .reading{border:1px solid rgba(110,210,222,.6);background:linear-gradient(180deg,rgba(14,40,44,.55),rgba(10,8,8,.75))}
#panel .reading h4{color:var(--teal-bright)}
#panel .reading p{font-family:"Cormorant Garamond",serif;font-size:19px;line-height:1.55;margin:0 0 12px}
#panel .reading .k{font-family:"Cinzel",serif;font-size:12.5px;letter-spacing:.08em;color:var(--teal-bright);display:block;margin-bottom:2px}
#panel .reading .seq{display:flex;flex-wrap:wrap;gap:4px;margin:4px 0 14px}
#panel .reading .seq i{width:14px;height:14px;border-radius:50%;display:inline-block}
@media (prefers-reduced-motion:reduce){.bub.thread{animation:none;opacity:1;transform:none}}
/* 1.0.9: roads walked to their ends; the way on after a life; returning to a life */
.bub.walked{border-color:rgba(232,184,99,.55);opacity:.92}
.bub.walked::before{content:"✦ walked to its ends";display:block;margin:-4px 0 5px;font-family:"Cinzel",serif;font-style:normal;
  font-size:10.5px;letter-spacing:.14em;color:rgba(232,184,99,.85);text-shadow:0 1px 8px #000;white-space:nowrap}
#panel .nextlife{margin:6px 0 18px;padding:14px 12px 16px;text-align:center;border-top:1px solid rgba(232,184,99,.25);border-bottom:1px solid rgba(232,184,99,.25)}
#panel .nextlife .lead{font-family:"Cormorant Garamond",serif;font-style:italic;font-size:19px;line-height:1.45;color:var(--bone);margin:0 0 6px}
#panel .nextlife .ask{font-family:"Cormorant Garamond",serif;font-style:italic;font-size:19px;line-height:1.45;color:var(--gold-bright);margin:0 0 12px}
#panel .nextlife .cta{margin:4px}
/* start gate */
#start{position:fixed;inset:0;z-index:40;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:.2em;
  background:radial-gradient(120% 90% at 50% 30%, #241528 0%, #140d0b 55%, #0b0705 100%);cursor:pointer;text-align:center;padding:0 24px}
#start h1{font-family:"Cinzel",serif;font-weight:600;letter-spacing:.16em;font-size:clamp(40px,12vw,78px);margin:0;color:var(--bone);text-shadow:0 2px 30px #000}
#start .sb{font-family:"Cormorant Garamond",serif;font-style:italic;color:var(--ink);opacity:.85;font-size:clamp(17px,4.4vw,22px);margin-top:.2em}
#start .go{margin-top:2.2em;font-family:"Cinzel",serif;font-size:13px;letter-spacing:.22em;color:var(--mute);animation:pulse 2.2s ease-in-out infinite}
#start .build{position:absolute;bottom:calc(14px + env(safe-area-inset-bottom,0px));left:0;right:0;font-family:"Cinzel",serif;font-size:11px;letter-spacing:.12em;color:var(--mute);opacity:.45}
#start .build a{color:var(--mute)}
/* the spider drops on its silk */
#drop{position:absolute;top:0;left:80%;width:0;height:0;pointer-events:none;transform-origin:0 0}
#drop .silk{position:absolute;left:0;top:0;width:1px;height:1px;background:linear-gradient(rgba(243,207,114,.15),rgba(243,207,114,.75));transform-origin:0 0;transform:scaleY(0)}
#drop .dspider{position:absolute;left:-34px;top:0;width:68px;height:68px;opacity:0;filter:drop-shadow(0 0 10px rgba(217,164,65,.55))}
#drop .dspider svg{width:100%;height:100%;transform:rotate(180deg)}
#drop .dspider .legsA,#drop .dspider .legsB{transform-box:fill-box;transform-origin:50% 50%;animation:legstep 1.6s ease-in-out infinite}
#drop .dspider .legsB{animation-delay:-.8s}
@media (prefers-reduced-motion:reduce){#drop{display:none}}
#startopts{display:none;flex-direction:column;align-items:center;gap:12px;margin-top:2em;width:min(320px,86vw)}
#startopts.on{display:flex}
#startopts button{width:100%;font-family:"Cinzel",serif;font-weight:600;font-size:13px;letter-spacing:.08em;border-radius:999px;padding:14px 18px;cursor:pointer;border:none}
#startopts .resume{background:linear-gradient(180deg,#6fd0de,#3f9fb0);color:#06201f;box-shadow:0 8px 26px -10px rgba(110,210,222,.9)}
#startopts .fresh{background:linear-gradient(180deg,#f3cf72,#d9a441);color:#1a0c07}
#startopts .small{font-family:"Cormorant Garamond",serif;font-weight:500;font-style:italic;font-size:14px;color:var(--mute);margin-top:-4px}
#startopts .wipe{background:none;color:var(--mute);font-weight:500;font-size:12px;text-decoration:underline;padding:6px}
#startopts .wipe.armed{color:#ff9a63}
body.hasopts #start .go{display:none}
#start.hide{opacity:0;pointer-events:none;transition:opacity 1s ease}
@keyframes pulse{0%,100%{opacity:.3}50%{opacity:.75}}
@media (prefers-reduced-motion:reduce){body.cine #cam{animation:none}#grain{animation:none}.lid{display:none}.art.live{animation:none}.bub.rise{animation:none;opacity:1;transform:none}#embers{display:none}.ln.cursor::after{animation:none}#start .go{animation:none}}
</style></head><body class="cine">
<div id="stage">
  <div id="cam"><div class="art" id="artA"></div><div class="art" id="artB"></div><div id="tone"></div><div id="flicker"></div></div>
  <canvas id="embers"></canvas>
  <div id="grade"></div>
  <div id="grain"></div>
</div>
<div class="lid" id="lidT"></div><div class="lid" id="lidB"></div>
<div class="hud" id="hud"><span>KAVASHA</span><span class="meta" id="meta"></span><span class="thr" id="thr"></span></div>
<button class="sound" id="sound" aria-label="sound">&#9834;</button>
<div id="scenelabel"></div>
<div id="caption"><div id="lines"></div></div>
<div id="taphint">tap to move on &rsaquo;</div><div id="lifetip">The web is slowly closing over this moment. Choose before it covers you.</div>
<div id="fork"><div id="qwrap"><div class="role">YOU ARE KAVASHA</div><div id="qtext"></div></div><div id="bubbles"></div></div>
<div id="panel"><div class="wrap" id="app"></div></div>
<button id="skip">SKIP &#8250;</button>
<div id="hymn"><div class="sa"></div><div class="tr">pra devatrā brahmaṇe gātur etu · apo acchā manaso na prayukti</div><div class="src">Ṛgveda 10.30 · the hymn to the Waters, seen by Kavaṣa Ailūṣa</div></div>
<button id="hintbtn" aria-label="hint">&#10022; HINT</button>
<button id="againbtn" aria-label="hear it again">&#8634; HEAR IT AGAIN</button>
<div id="hintsheet"><div class="card"><button class="x" aria-label="close">&#10005;</button>
  <h4>&#10022; A HINT FROM THE WEB</h4><p class="lead"></p><div class="out"></div>
  <button class="hb" data-a="show">&#10022; Show me a hidden Kavasha</button></div></div>
<audio id="aud-shloka" loop></audio>
<div id="start">
  <h1>KAVASHA</h1>
  <div class="sb">The thirst that would not die</div>
  <div class="go">&#9654;&ensp;TAP TO BEGIN</div>
  <div id="startopts"></div>
  <div id="drop"><div class="silk"></div><div class="dspider"></div></div>
  <div class="build">build __BUILD__ &middot; <a href="privacy.html" onclick="event.stopPropagation()">privacy</a></div>
</div>

<script>
/* ===== v1 engine, verbatim (kavasha.html) ===== */
__ENGINE__
</script>
<script>
/* ===== Reborn: presentation layer over the v1 engine ===== */
const FX = __FX__;
const IMG = __IMG__, HOME = __HOME__, SCENES = __SCENES__, SCREENS = __SCREENS__, MUS = __MUS__, VO = __VO__;

/* ---------- art ---------- */
const imgCache={};
function preload(key){ if(key && IMG[key] && !imgCache[key]){ const i=new Image(); i.src=IMG[key]; imgCache[key]=i; } }
function preloadNext(id){ const n=STORY[id]; if(n && n.choices) n.choices.forEach(c=>{ const d=SCENES[c.to]; if(d) preload(d.art); }); }
let layerTop=document.getElementById("artA"), layerBot=document.getElementById("artB"), curArt=null;
/* the camera is Kavasha's eyes: start wide, drift toward what he is looking at, move in at the choice */
function focusOf(key){ return (FX[key]&&FX[key].f)||[.5,.42]; }
function shotT(pt, s){                              // frame point pt at scale s, never showing an edge
  const lim=(s-1)/2*100, cl=v=>Math.max(-lim,Math.min(lim,v));
  return `translate(${cl(-(pt[0]-.5)*s*100).toFixed(2)}%, ${cl(-(pt[1]-.5)*s*100).toFixed(2)}%) scale(${s})`;
}
let camPt=[.5,.45], camS=1.04;
function camTo(el, scale, ms, easing, pt){
  if(pt) camPt=pt; camS=scale;
  if(reduce){ el.style.transform=""; return; }
  const cur=getComputedStyle(el).transform; el.getAnimations().forEach(a=>a.cancel());
  el.animate([{transform:cur==="none"?shotT(camPt,1.04):cur},{transform:shotT(camPt,scale)}],{duration:ms,easing:easing||"ease-in-out",fill:"forwards"});
}
function pathOf(key){ const c=FX[key]||{}; return c.path || [[.5,.42], focusOf(key)]; }
function camShot(i){                                 // one camera move per narrated line: pan to the next point, push a little closer
  if(!curArt) return; const P=pathOf(curArt), pt=P[Math.min(i,P.length-1)];
  camTo(layerTop, 1.12+Math.min(i,4)*0.045, 7000, "cubic-bezier(.45,.05,.3,1)", pt);
}
function showArt(key, wide){
  if(!key) return;
  if(key===curArt){ return; }
  curArt=key; preload(key);
  [layerTop,layerBot]=[layerBot,layerTop];
  const P=pathOf(key); camPt=P[0]; layerTop.style.transformOrigin="50% 50%";
  layerTop.style.backgroundImage=`url(${IMG[key]})`;
  layerTop.getAnimations().forEach(a=>a.cancel()); layerTop.style.transform=shotT(camPt,1.05);
  layerTop.classList.add("show"); layerBot.classList.remove("show");
  camTo(layerTop, wide?1.10:1.16, wide?30000:9000, "cubic-bezier(.25,.1,.25,1)", camPt);
  setFX(key);
}
function lookInward(){ camTo(layerTop, 1.38, 2800, "cubic-bezier(.45,0,.2,1)", focusOf(curArt)); }
const lidsOn=()=>document.body.classList.add("blink"), lidsOff=()=>document.body.classList.remove("blink");
async function blinkClose(){ if(reduce) return; lidsOn(); await pause(300); }
function blinkOpen(){ setTimeout(lidsOff, 140); }
const linesEl=document.getElementById("lines"), labelEl=document.getElementById("scenelabel"), gradeEl=document.getElementById("grade");
const reduce=matchMedia("(prefers-reduced-motion:reduce)").matches;
const pause=ms=>new Promise(r=>setTimeout(r,ms));
function clearLines(){linesEl.innerHTML="";}
function setLabel(t){ labelEl.classList.remove("in"); if(!t) return; setTimeout(()=>{labelEl.textContent=t; labelEl.classList.add("in");},250); }
let skip=false, typing=false, curVO=null, runToken=0;

/* ---------- narration: typing paced to the spoken clip ---------- */
function stopVO(){ if(curVO){ try{curVO.pause();}catch(e){} curVO=null; MUSIC.duck(false);} }
function playVO(id){
  stopVO(); if(!id || !VO[id] || !MUSIC.isOn()) return null;
  try{ const a=new Audio(VO[id]); a.volume=1.0; curVO=a; MUSIC.duck(true);
    a.onended=()=>{ if(curVO===a){ curVO=null; MUSIC.duck(false);} };
    a.play().catch(()=>{ MUSIC.duck(false); }); return a; }catch(e){ MUSIC.duck(false); return null; }
}
function typeLine(obj, q){
  const text=obj.t, tok=runToken;
  return new Promise(res=>{
    const prev=linesEl.querySelector(".cursor"); if(prev) prev.classList.remove("cursor");
    [...linesEl.children].forEach(o=>{ o.classList.add("out"); setTimeout(()=>o.remove(),750); });
    const d=document.createElement("div"); d.className="ln"+(q?" q":"")+(obj.cls?" "+obj.cls:"")+" cursor";
    linesEl.appendChild(d); void d.offsetWidth; d.classList.add("in");
    skip=false; typing=true;
    let perChar=null; const a=playVO(obj.vo);
    if(a){ const setPace=()=>{ const dur=a.duration; if(dur&&isFinite(dur)) perChar=Math.max(24,(dur*1000*0.9)/text.length); };
      if(a.readyState>=1) setPace(); else a.addEventListener("loadedmetadata",setPace,{once:true}); }
    const done=f=>{ typing=false; res(!!f); };
    if(reduce){ d.textContent=text; return done(); }
    let i=0;
    (function step(){
      if(tok!==runToken){ return done(); }
      if(skip){ d.textContent=text; skip=false; return done(true); }
      d.textContent=text.slice(0,++i);
      if(i>=text.length) return done();
      if(perChar){ return setTimeout(step, perChar); }
      const c=text[i-1]; let dl=46;
      if(c===" ") dl=30; if(",;:".includes(c)) dl=300; if("—".includes(c)) dl=260;
      if(".!?”".includes(c)) dl=520;
      setTimeout(step, dl);
    })();
  });
}
async function playBeats(beats, q){
  const tok=runToken; let lineNo=0;
  for(const b of beats){
    clearLines(); await pause(500); if(tok!==runToken) return false;
    for(const ln of b){ camShot(lineNo++); if(/\bhymn\b/i.test(ln.t)) floatHymn(); const cut=await typeLine(ln,q); if(tok!==runToken) return false;
      await waitOrTap(cut ? Math.min(4200, 1000+ln.t.length*32) : 800); if(tok!==runToken) return false; }
    await pause(300);
  }
  const cur=linesEl.querySelector(".cursor"); if(cur) cur.classList.remove("cursor");
  return tok===runToken;
}
/* 1.1.0 tap to move on: a tap finishes the line; a second tap moves to the next */
let tapWake=null, taps=0; try{ taps=+localStorage.getItem("reborn_taps")||0; }catch(e){}
function waitOrTap(ms){ return new Promise(r=>{ const t=setTimeout(()=>{ tapWake=null; r(); },ms); tapWake=()=>{ clearTimeout(t); tapWake=null; r(); }; }); }
function tapSkip(){ let acted=false;
  if(typing){ skip=true; stopVO(); acted=true; } else if(tapWake){ stopVO(); tapWake(); acted=true; }
  if(acted && taps<4){ taps++; try{ localStorage.setItem("reborn_taps",taps); }catch(e){} } }
const tapHint=document.getElementById("taphint");
setInterval(()=>{ tapHint.classList.toggle("on", taps<4 && typing && document.body.classList.contains("cine") && phase!=="fork"); }, 300);
document.getElementById("stage").addEventListener("click",tapSkip);
document.getElementById("caption").addEventListener("click",tapSkip);
// the v1 life clock may run out mid-scene: stop the scene so the veil owns the screen
setInterval(()=>{ if(timeUp && document.body.classList.contains("cine") && (typing||curVO||phase==="fork")){ runToken++; stopVO(); typing=false; phase="veil"; } }, 300);

/* ---------- switching between the cinematic layer and v1's screens ---------- */
const forkEl=document.getElementById("fork"), qwrap=document.getElementById("qwrap"), qEl=document.getElementById("qtext"), bubWrap=document.getElementById("bubbles");
let phase="", seenIntro=false;
function refreshMeta(){ document.getElementById("meta").textContent=`LIFE ${STATE.lives||1} · WEB ${String(foundCount()).padStart(2,"0")}/${TOTAL}`; }
function resetCinema(){ const hy=document.getElementById("hymn"); if(hy) hy.classList.remove("on"); runToken++; stopVO(); typing=false; forkEl.classList.remove("on"); qwrap.classList.remove("in"); bubWrap.innerHTML="";
  document.getElementById("caption").style.opacity=1; gradeEl.classList.remove("inward"); clearLines(); setLabel(""); }
function cinema(){ if(typeof againBtn!=="undefined") againBtn.classList.remove("on"); resetCinema(); blinkOpen(); stopHeart(); document.body.classList.add("cine"); gradeEl.classList.remove("panel"); refreshMeta(); window.scrollTo(0,0); }
function panel(art, mood){ resetCinema(); blinkOpen(); stopHeart(); document.body.classList.remove("cine"); gradeEl.classList.add("panel"); showArt(art, true); MUSIC.scene(mood); }
document.getElementById("hud").addEventListener("click",ev=>{ ev.stopPropagation(); go("web"); });

/* ---------- v1's own screens: same functions, same text, shown as panels over the painting ---------- */
const V1 = { renderTitle, renderLeaf, renderWeb, renderStageCompare, renderCrown, renderMeet };
let homeTold=false, skipHome=false, forceHome=false;
const skipBtn=document.getElementById("skip");
skipBtn.addEventListener("click",ev=>{ ev.stopPropagation(); skipHome=true; runToken++; stopVO(); typing=false; });
async function tellHome(){                       // the legend, narrated over the paintings, then the invitation
  cinema(); onFork=false; hideVeil(); phase="home"; skipHome=false; skipBtn.classList.add("on");
  const tok=runToken;
  for(const b of HOME){ showArt(b.art); MUSIC.scene(b.mood);
    if(!await playBeats([b.lines])) break; await pause(500); if(tok!==runToken) break; }
  skipBtn.classList.remove("on");
  seenIntro=true; if(tok===runToken || skipHome) markHeard("home");
  return tok===runToken || skipHome;             // false: the player went somewhere else meanwhile
}
renderTitle = async function(){
  if(!homeTold){ homeTold=true; const want=forceHome || !(HEARD.home || foundCount()); forceHome=false;
    if(want){ if(!await tellHome()) return; } else seenIntro=true; }
  panel(...SCREENS.title); V1.renderTitle();
  const row=[...document.querySelectorAll("#app .center")].find(e=>e.textContent.includes("Step into the sand"));
  if(row){ const b=document.createElement("span"); b.className="cta ghost"; b.textContent="▶ Hear the story";
    b.onclick=()=>{ homeTold=false; forceHome=true; renderTitle(); }; row.appendChild(b);
    const r=loadResume();
    if(r){ const c=document.createElement("span"); c.className="cta resume"; c.textContent="↻ Continue your walk — "+STORY[r.fork].scene.toLowerCase().replace(/(^|\s)\S/g,x=>x.toUpperCase());
      c.onclick=()=>{ initAudio(); startLifeClock(); trail=r.trail||[]; seenIntro=true; go(r.fork); }; row.insertBefore(c,row.firstChild);
      const st=[...row.children].find(e=>e.textContent.includes("Step into the sand")); if(st) st.textContent="Begin a new walk"; }
    if(foundCount() || r){ const w=document.createElement("button"); w.className="wipe"; w.textContent="Start over completely";
      let armed=null;
      w.onclick=()=>{ if(!armed){ w.classList.add("armed"); w.textContent="Tap again to erase all your lit strands, crowns and lives";
          armed=setTimeout(()=>{ armed=null; w.classList.remove("armed"); w.textContent="Start over completely"; },5000); return; }
        clearTimeout(armed); clearResume(); clearHeard(); try{ localStorage.removeItem(KEY); sessionStorage.removeItem("reborn_hint"); }catch(e){}
        STATE=loadState(); setHint(null); refreshMeta(); homeTold=false; renderTitle(); };
      row.parentNode.insertBefore(w,row.nextSibling); } }
};
renderStageCompare = function(s){ panel(...SCREENS.stage); V1.renderStageCompare(s); };
renderMeet         = function(c){ panel(...SCREENS.meet);  V1.renderMeet(c); };

/* ---------- hints: unlocked with the second crown; a golden thread leads to a hidden Kavasha ---------- */
const REACH={};                                   // node -> set of verdicts reachable from it
(function reach(){ const memo=id=>{ if(REACH[id]) return REACH[id]; const n=STORY[id], r=new Set();
  REACH[id]=r; if(n.type==="leaf") r.add(id); else n.choices.forEach(c=>memo(c.to).forEach(x=>r.add(x))); return r; };
  Object.keys(STORY).forEach(memo); })();
let HINT=null, lastHint=null;
try{ HINT=sessionStorage.getItem("reborn_hint")||null; }catch(e){}
function setHint(t){ HINT=t; try{ t?sessionStorage.setItem("reborn_hint",t):sessionStorage.removeItem("reborn_hint"); }catch(e){}
  document.getElementById("thr").textContent = t ? "✦ following the thread" : ""; }
setHint(HINT);
function crownsHeld(){ const c=STATE.crowns||{}; return ["ascending","discerning","king"].filter(k=>c[k]).length; }
function hintUnlocked(){ return crownsHeld()>=2 && foundCount()<TOTAL; }
function threadChoice(nodeId){ if(!HINT) return -1; const n=STORY[nodeId];
  return n.choices.findIndex(c=>c.to===HINT || (REACH[c.to] && REACH[c.to].has(HINT))); }
function pickHidden(){                          // a hidden Kavasha; mid-scene, prefer one still reachable from here
  let hidden=KAVASHAS.filter(k=>!STATE.found[k.id]);
  const here=(phase==="fork"||phase==="story") && currentFork && REACH[currentFork];
  const near=here ? hidden.filter(k=>REACH[currentFork].has(k.id)) : [];
  if(near.length) hidden=near;
  let pick=hidden[Math.floor(Math.random()*hidden.length)];
  if(hidden.length>1 && lastHint) while(pick.id===lastHint) pick=hidden[Math.floor(Math.random()*hidden.length)];
  lastHint=pick.id; return pick;
}
const hintBtn=document.getElementById("hintbtn"), hintSheet=document.getElementById("hintsheet"), hintOut=hintSheet.querySelector(".out");
function updateHintBtn(){ const on=hintUnlocked() && !document.getElementById("start"); hintBtn.classList.toggle("on", on); document.body.classList.toggle("hintable", on); }
setInterval(updateHintBtn, 600);
function closeHint(){ hintSheet.classList.remove("on"); }
hintSheet.addEventListener("click",ev=>{ if(ev.target===hintSheet) closeHint(); });
hintSheet.querySelector(".x").addEventListener("click",ev=>{ ev.stopPropagation(); closeHint(); });
hintBtn.addEventListener("click",ev=>{ ev.stopPropagation();
  const left=TOTAL-foundCount();
  hintSheet.querySelector(".lead").textContent=`${left===1?"One Kavasha still hides":left+" Kavashas still hide"} in the web. Want the web to show you where one waits?`;
  hintOut.innerHTML=""; hintSheet.querySelector('[data-a="show"]').textContent="✦ Show me a hidden Kavasha";
  hintSheet.classList.add("on"); });
hintSheet.querySelector('[data-a="show"]').addEventListener("click",function(ev){ ev.stopPropagation();
  const pick=pickHidden(), sm=STAGE_META[pick.stage];
  const inScene=(phase==="fork"||phase==="story") && currentFork && REACH[currentFork] && REACH[currentFork].has(pick.id);
  const fc=STORY.fork1.choices.find(c=>c.to===pick.id || (REACH[c.to] && REACH[c.to].has(pick.id)));
  hintOut.innerHTML=`<p class="reveal">In <b style="color:${sm.color}">${sm.name}</b> waits the one who <em>${pick.ess}</em>.</p>
    ${inScene?`<p class="note">His road runs through this very moment.</p>`:`<p class="note">The road to him begins: “${fc?fc.t:""}”</p>`}
    <div><button class="hb teal" data-a="walk">${inScene?"✦ Follow the thread from here":"Walk with the golden thread →"}</button></div>`;
  hintOut.querySelector('[data-a="walk"]').onclick=e=>{ e.stopPropagation(); setHint(pick.id); closeHint();
    if(inScene){                                                     // light the thread on the choices already showing
      const ci=threadChoice(currentFork); const n=STORY[currentFork];
      [...bubWrap.children].forEach(b=>{ if(n.choices[ci] && b.dataset.ci==ci) b.classList.add("thread"); });
    } else startRun(); };
  this.textContent="✦ Another hint";
});
function placeAfter(el, node){ if(el && node) el.parentNode.insertBefore(node, el.nextSibling); }

/* ---------- the King's reading: what this player's own web says about ownership and discernment ---------- */
function webReading(){
  const order=KAVASHAS.filter(k=>STATE.found[k.id]).sort((a,b)=>STATE.found[a.id].attempt-STATE.found[b.id].attempt);
  if(order.length<TOTAL) return null;
  const st=k=>k.stage, first=order[0], attempts=STATE.attempts||order.length, repeats=Math.max(0,attempts-TOTAL), lives=STATE.lives||1;
  const firstOwnedPos=order.findIndex(k=>k.stage>=4)+1;
  const doneAt=s=>Math.max(...stageNodes(s).map(k=>STATE.found[k.id].attempt));
  const firstStage=[1,2,3,4,5].sort((a,b)=>doneAt(a)-doneAt(b))[0];
  const half=Math.floor(order.length/2), avg=a=>a.reduce((x,k)=>x+st(k),0)/a.length;
  const climb=avg(order.slice(half))-avg(order.slice(0,half));
  const FIRST={
    1:`Your first life handed its worth away — to agreement, or to a vengeance that kept them at the centre. Many begin here: the first instinct under insult is to accept the verdict or to answer it with the same weapon. Your web began on the floor, which means every height after it was climbed, not given.`,
    2:`Your first life reacted — a curse flung, or a peace performed. Your instinct meets a wound with a stance. Seeing the stance as a stance, and not as strength, is where your discernment began.`,
    3:`Your first life borrowed its worth — a seat, a crowd, a mercy that needed to be seen. Your instinct reaches for belonging. Leased worth feels like safety until it is called back; your web shows you learned to tell the difference.`,
    4:`Your first life turned inward and found the Waters. Your instinct, when cast out, already knows the way to the river. The practice for you is to keep choosing it when the stakes are higher than a game.`,
    5:`Your first life tried to carry the water to others. Your instinct is to free more than yourself. Your web's quiet lesson: you cannot conquer the water for another — you can only reach it, and leave the door open.`};
  const OWN = firstOwnedPos<=3
    ? `Ownership came early — by your ${["","first","second","third"][firstOwnedPos]} life you had turned inward. You find the source quickly; the rest of your web was learning why the other roads exist.`
    : firstOwnedPos<=10
    ? `Ownership arrived in your ${firstOwnedPos}th life. You looked at several of the borrowed and handed-away roads first — enough to know what you were turning away from.`
    : `You walked ${firstOwnedPos-1} lives before you first turned inward. You know the floors and the leases from inside — which is exactly what lets you recognise them in a real day, when they arrive dressed as reason.`;
  const DISC={1:`the floor — the roads where worth is handed away`,2:`the false heights — reactions that look like strength`,3:`the borrowed heights — worth on loan`,
    4:`owned worth, walked alone`,5:`owned worth, turned outward for others`}[firstStage];
  const REP = repeats===0 ? `You never walked the same life twice — every walk found someone new. That is rare: you sought difference on purpose.`
    : repeats<=10 ? `You re-walked a known road ${repeats} time${repeats>1?"s":""} across ${attempts} walks. You mostly moved toward what you had not yet seen — a deliberate eye.`
    : repeats<=30 ? `You re-walked known roads ${repeats} times across ${attempts} walks. Habit pulled you back to familiar answers — as it does for all of us — and you kept stepping out of it.`
    : `You re-walked known roads ${repeats} times across ${attempts} walks. Your favourite answers kept calling you back — that is honest, it is how a life is lived — and still you found every one. Discernment, for you, is patience.`;
  const vis=STATE.visits||{}, back=order.slice().sort((a,b)=>(vis[b.id]||1)-(vis[a.id]||1))[0], nBack=vis[back.id]||1;
  const nmT=t=>t.toLowerCase().replace(/(^|[\s·&])([a-z])/g,(m,a,b)=>a+b.toUpperCase());
  const PATTERN={
    zero:`Handing your worth away is the door you keep reaching for. Notice it in a real day: the moment you agree with a verdict only to make the hurt stop.`,
    false:`A reaction that looks like strength is the door you keep reaching for. Notice it in a real day: the moment anger, or a calm you do not feel, answers for you.`,
    borrowed:`Borrowed worth is the door you keep reaching for: a seat, a crowd, someone's approval. Notice it in a real day: the moment you need to be seen in order to feel whole.`,
    owned:`And it is an owned road. When you return, you return to the river. Keep choosing it when the stakes are real.`};
  const BACK = nBack<2 ? `You never walked into the same life twice. Each walk, you chose a new road on purpose.`
    : `${TIMES(nBack).replace(/^./,c=>c.toUpperCase())} you walked into <b>${nmT(back.nm)}</b>. ${PATTERN[STORY[back.id].own]}`;
  const TIME = lives<=1 ? `Time never ran out on you — you chose before the web could close.`
    : `Time ran out on you ${lives-1} time${lives>2?"s":""}, and each time you came back. The web rewards the one who returns.`;
  const CLIMB = climb>0.6 ? `Your web climbs: your early lives sat lower, your later ones higher. You practised your way upward.`
    : climb<-0.6 ? `Your web descends: you found the heights first, then went down to understand the floors. You studied the shadow after seeing the light.`
    : `Your web is level: you moved between the heights and the floors throughout, testing one against the other.`;
  const dots=order.map(k=>`<i title="${k.nm}" style="background:${STAGE_META[k.stage].color}"></i>`).join("");
  const d=document.createElement("div"); d.className="block reading";
  d.innerHTML=`<h4>✦ WHAT YOUR WEB SAYS</h4>
    <p class="note">Twenty-two lives, in the order you found them:</p><div class="seq">${dots}</div>
    <p><span class="k">YOUR FIRST INSTINCT</span>${FIRST[first.stage]}</p>
    <p><span class="k">OWNERSHIP</span>${OWN}</p>
    <p><span class="k">DISCERNMENT</span>The first height you could see whole was ${DISC}. ${REP}</p>
    <p><span class="k">THE ROAD YOU RETURNED TO</span>${BACK}</p>
    <p><span class="k">HOW YOU CLIMBED</span>${CLIMB} ${TIME}</p>
    <p class="note">A mirror, not a verdict. Walk again with this in mind — choose the way you would in a real day, and watch which Kavasha you become. Discernment and ownership are practised, not owned once.</p>
    <div class="center"><span class="cta teal" onclick="startRun()">Walk again, awake →</span></div>`;
  return d;
}
renderWeb = function(){ panel(...SCREENS.web); V1.renderWeb();
  const crownRow=[...document.querySelectorAll("#app .center")].find(e=>e.querySelector("span[onclick]") || e.textContent.includes("KAVASHA"));
  const anchor=crownRow||document.querySelector("#app .legend");
  const r=webReading(); if(r) placeAfter(anchor, r);
};
renderCrown = function(t){ panel(...SCREENS.crown); V1.renderCrown(t);
  if(t==="king"){ const r=webReading(); const narr=document.querySelector("#app p.narr"); if(r) placeAfter(narr, r); } };

/* ---------- the fork: v1's screen state, Reborn's cinematic scene ---------- */
async function leavePanel(){
  if(document.body.classList.contains("cine")) return;
  const p=document.getElementById("panel"); p.classList.add("leaving"); gradeEl.classList.remove("panel");
  await pause(900); p.classList.remove("leaving");
}
/* resume: where this player last stood (Reborn-only; v1's progress state is untouched) */
const RKEY="reborn_resume";
/* 1.1.0 fast replays: a scene already heard goes straight to its choice; "Hear it again" still tells it */
const HKEY="reborn_heard"; let HEARD={}; try{ HEARD=JSON.parse(localStorage.getItem(HKEY))||{}; }catch(e){}
function markHeard(k){ HEARD[k]=1; try{ localStorage.setItem(HKEY, JSON.stringify(HEARD)); }catch(e){} }
function clearHeard(){ HEARD={}; try{ localStorage.removeItem(HKEY); }catch(e){} }
async function arriveAgain(tok){ clearLines(); const d=document.createElement("div"); d.className="ln seen"; d.textContent="You have stood here before.";
  linesEl.appendChild(d); void d.offsetWidth; d.classList.add("in"); await waitOrTap(1300); return tok===runToken; }
function saveResume(id){ try{ localStorage.setItem(RKEY, JSON.stringify({fork:id, trail:trail.slice()})); }catch(e){} }
function loadResume(){ try{ const r=JSON.parse(localStorage.getItem(RKEY)); if(r && STORY[r.fork] && STORY[r.fork].type==="fork") return r; }catch(e){} return null; }
function clearResume(){ try{ localStorage.removeItem(RKEY); }catch(e){} }
/* hear it again: once per scene, replays that scene's narration, the life clock waits */
const againBtn=document.getElementById("againbtn"); let againUsed=false, againFn=null;
againBtn.addEventListener("click",ev=>{ ev.stopPropagation(); if(againFn && !againUsed){ againUsed=true; againBtn.classList.remove("on"); againFn(); } });
renderFork = async function(id){
  const n=STORY[id], sc=SCENES[id];
  await leavePanel(); saveResume(id); againUsed=false; againFn=null; againBtn.classList.remove("on");
  lastKind="story"; lastView=id; onFork=true; currentFork=id; audioForScreen(); updateVeil();   // as v1's renderFork
  cinema(); const tok=runToken;
  phase="story"; preloadNext(id); showArt(sc.art); MUSIC.scene(sc.mood); setLabel(n.scene);
  const heard=!!HEARD["f:"+id];
  if(heard){ if(!await arriveAgain(tok)) return; }
  else { if(!await playBeats(sc.beats,false)) return; markHeard("f:"+id); }
  await pause(heard?200:500); if(tok!==runToken) return;
  const openFork=()=>{
    phase="fork"; document.getElementById("caption").style.opacity=0; gradeEl.classList.add("inward"); forkEl.classList.add("on");
    lookInward(); startHeart();
    if(sc.q){ qEl.textContent=sc.q.t; qwrap.style.display=""; setTimeout(()=>qwrap.classList.add("in"),120); playVO(sc.q.vo); }
    else qwrap.style.display="none";
    if(!againUsed && sc.beats.length) againBtn.classList.add("on");
  };
  openFork();
  againFn=async()=>{
    if(phase!=="fork" || tok!==runToken) return;
    phase="replay"; onFork=false; stopVO(); stopHeart(); forkEl.classList.remove("on"); qwrap.classList.remove("in");
    gradeEl.classList.remove("inward"); document.getElementById("caption").style.opacity=1; showArt(sc.art);
    camTo(layerTop, 1.12, 1500, "ease-out", pathOf(sc.art)[0]);
    if(!await playBeats(sc.beats,false)) return;
    await pause(400); if(tok!==runToken) return;
    onFork=true; openFork();
  };
  const order = n.choices.map((c,i)=>i); const shown = n.choices.length>1 ? shuffle(order) : order;   // v1 shuffles too
  const thread = n.choices.length>1 ? threadChoice(id) : -1;
  shown.forEach((ci,idx)=>{ const c=n.choices[ci];
    const walked = ci!==thread && !c.silent && n.choices.length>1 && REACH[c.to] && [...REACH[c.to]].every(x=>STATE.found[x]);
    const b=document.createElement("div"); b.className="bub "+sc.glow[ci]+(ci===thread?" thread":"")+(walked?" walked":""); b.dataset.ci=ci;
    b.textContent = c.silent ? c.t : "“"+c.t+"”";
    bubWrap.appendChild(b);
    setTimeout(()=>{ if(tok===runToken) b.classList.add("rise"); }, (sc.q?1400:500) + idx*560);
    b.addEventListener("click",async ev=>{ ev.stopPropagation();
      if(phase!=="fork" || tok!==runToken || timeUp) return; phase="chosen"; againBtn.classList.remove("on");
      [...bubWrap.children].forEach(x=>{ if(x!==b){x.classList.remove("rise"); x.classList.add("gone");} });
      b.classList.remove("rise"); b.classList.add("chosen"); qwrap.classList.remove("in"); stopVO(); chime();
      stopHeart(); await pause(900); if(tok!==runToken) return;
      await blinkClose(); if(tok!==runToken){ lidsOff(); return; }
      if(!c.silent) trail.push(c.t); go(c.to);                                                       // as v1's renderFork
    });
  });
  maybeSpider(0.22);
};

/* ---------- the verdict: narrated ending, then v1's own result screen (which records the path) ---------- */
renderLeaf = async function(id){
  await leavePanel(); clearResume(); againBtn.classList.remove("on");
  const sc=SCENES[id]; onFork=false; hideVeil();
  cinema(); const tok=runToken; phase="leaf";
  showArt(sc.art); MUSIC.scene(sc.mood); setLabel(kmeta(id).nm);
  const heard=!!HEARD["l:"+id];
  const ok = heard ? true : await playBeats(sc.beats,true);
  if(tok!==runToken && !ok) return;
  if(!heard && ok) markHeard("l:"+id);
  await pause(heard?150:700); if(tok!==runToken) return;
  const newLife=!STATE.found[id];
  const wasThread = HINT===id, threadMissed = HINT && HINT!==id;
  STATE.visits=STATE.visits||{};                                   // 1.0.9: how often each life was walked into
  Object.keys(STATE.found).forEach(k=>{ if(!STATE.visits[k]) STATE.visits[k]=1; });
  STATE.visits[id]=(STATE.visits[id]||0)+1;                         // v1's renderLeaf saves STATE right after
  panel(sc.art, sc.mood); V1.renderLeaf(id); refreshMeta();
  addNextLife(id);
  if(newLife){ const c=document.querySelector("#app .topbar .count"); if(c) c.classList.add("pulse"); }
  const strand=[...document.querySelectorAll("#app > .fadein > p.center")][0];
  if(wasThread){ setHint(null); const p=document.createElement("p"); p.className="center"; p.style.color="#f3cf72";
    p.textContent="✦ The golden thread led you here ✦"; placeAfter(strand, p); }
  else if(threadMissed && STATE.found[HINT]){ setHint(null); }
};

/* 1.0.9: the way on after a life, right under its ending (v1's own buttons stay at the bottom) */
const TIMES=n=>["","once","twice","three times","four times","five times","six times","seven times","eight times","nine times","ten times"][n]||n+" times";
function addNextLife(id){
  const ending=document.querySelector("#app .leafcard .ending"); if(!ending) return;
  const n=(STATE.visits||{})[id]||1, owned=STORY[id].own==="owned", all=foundCount()>=TOTAL;
  const d=document.createElement("div"); d.className="nextlife";
  const lead = n>1 ? `You have walked into this life ${TIMES(n)}.`
    : all ? `Every life is found. Walk again, and see which one you return to.`
    : `Begin again. Choose differently, and another of the ${TOTAL} lives will find you.`;
  const ask = n>1 ? (owned ? `Perhaps this is the road your heart already knows.` : `What keeps bringing you back here?`) : "";
  d.innerHTML=`<p class="lead">${lead}</p>${ask?`<p class="ask">${ask}</p>`:""}<span class="cta teal" data-a="walk">Walk another life →</span>`;
  d.querySelector('[data-a="walk"]').onclick=ev=>{ ev.stopPropagation(); startRun(); };
  const crown=document.querySelector("#app .crownban");
  if(crown){ const c=document.createElement("span"); c.className="cta"; c.textContent="✦ A crown waits below ↓";
    c.onclick=ev=>{ ev.stopPropagation(); crown.scrollIntoView({behavior:"smooth",block:"center"}); }; d.appendChild(c); }
  placeAfter(ending, d);
}

/* ---------- the hymn ---------- */
const HYMN="प्र देवत्रा ब्रह्मणे गातुरेतु अपो अच्छा मनसो न प्रयुक्ति । महीं मित्रस्य वरुणस्य धासिं पृथुज्रयसे रीरधा सुवृक्तिम् ॥";
let hymnT=null;
function floatHymn(){
  const h=document.getElementById("hymn"), sa=h.querySelector(".sa");
  sa.innerHTML=HYMN.split(" ").map(w=>`<span>${w}</span>`).join(" ");
  h.classList.remove("on"); void h.offsetWidth; h.classList.add("on");
  [...sa.children].forEach((w,i)=>setTimeout(()=>w.classList.add("on"), 500+i*380));
  clearTimeout(hymnT); hymnT=setTimeout(()=>h.classList.remove("on"),13500);
}
/* ---------- living paintings: embers, dust, water shimmer, divine glow, flickering firelight ---------- */
const cv=document.getElementById("embers"), cx=cv.getContext("2d"); let W,H,parts=[], MODES=["embers"], FIRE=null;
const flickerEl=document.getElementById("flicker");
function setFX(key){ const c=FX[key]||{}; MODES=c.fx||[]; FIRE=c.fire||null;
  if(FIRE){ flickerEl.style.setProperty("--fx",FIRE[0]*100+"%"); flickerEl.style.setProperty("--fy",FIRE[1]*100+"%"); } else flickerEl.style.opacity=0; }
function sz(){W=cv.width=innerWidth*devicePixelRatio; H=cv.height=innerHeight*devicePixelRatio;}
const R=()=>Math.random(), DP=()=>devicePixelRatio;
function spawn(m){
  if(m==="embers"){ const x=FIRE? (FIRE[0]+(R()-.5)*.25)*W : R()*W, y=FIRE? FIRE[1]*H+R()*40 : H+R()*40;
    return {m,x,y,r:(.6+R()*1.8)*DP(),vx:(R()-.5)*.4*DP(),vy:-(.35+R()*.9)*DP(),a:.2+R()*.55,da:.0018,h:18+R()*26}; }
  if(m==="dust"){ return {m,x:-10,y:(.25+R()*.75)*H,r:(.4+R()*1.3)*DP(),vx:(.25+R()*.6)*DP(),vy:(R()-.55)*.12*DP(),a:.08+R()*.18,da:.0004,h:32}; }
  if(m==="shimmer"){ return {m,x:R()*W,y:(.62+R()*.36)*H,r:(6+R()*16)*DP(),vx:(R()-.5)*.15*DP(),vy:0,a:0,peak:.18+R()*.3,t:0,life:60+R()*90,h:180}; }
  return {m,x:(focusOf(curArt)[0]+(R()-.5)*.6)*W,y:H*(.55+R()*.45),r:(1+R()*2.4)*DP(),vx:(R()-.5)*.15*DP(),vy:-(.15+R()*.35)*DP(),a:.15+R()*.4,da:.0012,h:R()<.5?45:172};
}
let flick=0;
function loop(){
  cx.clearRect(0,0,W,H);
  const cap={embers:60,dust:45,shimmer:26,glow:34};
  for(const m of MODES){ const n=parts.filter(p=>p.m===m).length; if(n<cap[m] && R()<.5) parts.push(spawn(m)); }
  for(let i=parts.length-1;i>=0;i--){ const p=parts[i];
    if(!MODES.includes(p.m)) p.a-=.01;
    if(p.m==="shimmer"){ p.t++; p.a=p.peak*Math.sin(Math.PI*Math.min(1,p.t/p.life)); p.x+=p.vx; if(p.t>p.life){parts.splice(i,1);continue;}
      cx.beginPath(); cx.ellipse(p.x,p.y,p.r,p.r*.12,0,0,7); cx.fillStyle=`hsla(45,90%,88%,${p.a})`; cx.shadowBlur=6*DP(); cx.shadowColor=`hsla(45,90%,80%,${p.a})`; cx.fill(); continue; }
    p.x+=p.vx+Math.sin(p.y*.01)*.25; p.y+=p.vy; p.a-=p.da;
    if(p.y<-10||p.x>W+10||p.a<=0){parts.splice(i,1);continue;}
    cx.beginPath(); cx.arc(p.x,p.y,p.r,0,7);
    const col = p.m==="dust" ? `hsla(32,45%,75%,${p.a})` : p.m==="glow" ? `hsla(${p.h},85%,70%,${p.a})` : `hsla(${p.h},90%,60%,${p.a})`;
    cx.fillStyle=col; cx.shadowBlur=(p.m==="dust"?0:9)*DP(); cx.shadowColor=col; cx.fill(); }
  if(FIRE){ flick += (R()-.5)*.25; flick*=.9; flickerEl.style.opacity=(.55+flick+Math.sin(performance.now()/180)*.08).toFixed(3); }
  requestAnimationFrame(loop);
}
/* film grain, generated once */
(function(){ const g=document.createElement("canvas"); g.width=g.height=160; const c=g.getContext("2d"), im=c.createImageData(160,160);
  for(let i=0;i<im.data.length;i+=4){ const v=Math.random()*255; im.data[i]=im.data[i+1]=im.data[i+2]=v; im.data[i+3]=255; }
  c.putImageData(im,0,0); document.getElementById("grain").style.backgroundImage=`url(${g.toDataURL()})`; })();
/* 1.1.0 the web made legible: v1's veil, with its threads visible from early in a life (the darkening keeps v1's pace) */
const lifeTip=document.getElementById("lifetip"); let tipShown=false;
try{ tipShown=!!localStorage.getItem("reborn_lifetip"); }catch(e){}
updateVeil=function(){
  const v=ensureVeil();
  if(!onFork){ v.style.display="none"; v.style.pointerEvents="none"; v.classList.remove("closing"); return; }
  v.style.display="block";
  const p=Math.min(1, lifeElapsed/LIFE_MAX), ep=Math.pow(p,1.8), wp=Math.pow(p,1.15);
  const web=v.querySelector(".veil-web"), dark=v.querySelector(".veil-dark"), reinc=v.querySelector(".veil-reinc");
  if(timeUp){ v.style.pointerEvents="auto"; reinc.style.display="flex"; web.style.opacity="0.95"; dark.style.opacity="0.92"; v.classList.remove("closing"); }
  else { v.style.pointerEvents="none"; reinc.style.display="none"; web.style.opacity=(wp*0.9).toFixed(3); dark.style.opacity=(ep*0.82).toFixed(3);
    v.classList.toggle("closing", p>0.7);
    if(!tipShown && p>=0.15 && phase==="fork" && document.body.classList.contains("cine")){ tipShown=true;
      try{ localStorage.setItem("reborn_lifetip","1"); }catch(e){} lifeTip.classList.add("on"); setTimeout(()=>lifeTip.classList.remove("on"),7000); } }
};
/* 1.1.0 a soft chime when a choice is made */
function chime(){ if(!MUSIC.isOn()) return; const ctx=getCtx(); if(!ctx||ctx.state!=="running") return;
  const t=ctx.currentTime, m=ctx.createGain(); m.connect(ctx.destination);
  m.gain.setValueAtTime(.0001,t); m.gain.exponentialRampToValueAtTime(.06,t+.02); m.gain.exponentialRampToValueAtTime(.0001,t+1.4);
  [659.25,987.77].forEach((f,i)=>{ const o=ctx.createOscillator(); o.type="sine"; o.frequency.value=f; o.connect(m); o.start(t+i*.09); o.stop(t+1.45); }); }
/* a faint heartbeat while Kavasha chooses */
let heartT=null;
function thump(t0,g){ const ctx=getCtx(); if(!ctx) return; const o=ctx.createOscillator(), v=ctx.createGain();
  o.frequency.setValueAtTime(62,t0); o.frequency.exponentialRampToValueAtTime(38,t0+.18);
  v.gain.setValueAtTime(.0001,t0); v.gain.exponentialRampToValueAtTime(g,t0+.012); v.gain.exponentialRampToValueAtTime(.0001,t0+.28);
  o.connect(v); v.connect(ctx.destination); o.start(t0); o.stop(t0+.3); }
function startHeart(){ stopHeart(); if(!MUSIC.isOn()) return; const beat=()=>{ const ctx=getCtx(); if(!ctx||!MUSIC.isOn()) return; const t=ctx.currentTime+.02;
  thump(t,.22); thump(t+.26,.14); }; beat(); heartT=setInterval(beat,1150); }
function stopHeart(){ if(heartT){ clearInterval(heartT); heartT=null; } }
if(!reduce){ sz(); addEventListener("resize",sz); loop(); } else { cv.style.display="none"; }

/* ---------- music: scene loops, crossfaded; one switch for score + voice + v1's bells ---------- */
const MUSIC=(function(){
  const TARGET={lament:.55,suspense:.45,fury:.6,veil:.45,river:.55};
  const el={}, on={v:true}; let cur=null, ducked=false, ready=false;
  function fade(a,to,ms,cb){ if(!a) return; const from=a.volume, t0=performance.now();
    (function st(now){ const k=Math.min(1,(now-t0)/ms); a.volume=Math.max(0,Math.min(1,from+(to-from)*k));
      if(k<1) requestAnimationFrame(st); else if(cb) cb(); })(t0); }
  let gate=false;
  function level(m){ return (on.v? TARGET[m]:0) * (ducked?0.35:1) * (gate?0.5:1); }
  return {
    init(){ if(ready) return; ready=true; for(const m in MUS){ const a=new Audio(MUS[m]); a.loop=true; a.volume=0; a.preload="auto"; el[m]=a; } },
    scene(m){ if(!ready || !el[m]) return; const prev=cur; cur=m; const a=el[m];
      a.play().catch(()=>{}); fade(a, level(m), 1300);
      if(prev&&prev!==m){ const p=el[prev]; fade(p,0,1300,()=>{try{p.pause();}catch(e){}}); } },
    duck(on_){ ducked=on_; if(cur) fade(el[cur], level(cur), 350); },
    toggle(){ on.v=!on.v; soundOn=on.v; if(cur) fade(el[cur], level(cur), 300); if(!on.v) stopVO(); return on.v; },
    isOn(){ return on.v; },
    gate(g){ gate=g; if(cur) fade(el[cur], level(cur), g?3500:1500); }
  };
})();
document.getElementById("sound").addEventListener("click",ev=>{ev.stopPropagation();
  const on=MUSIC.toggle(); ev.currentTarget.innerHTML=on?"♪":"✕"; ev.currentTarget.style.opacity=on?"":"1";});

/* ---------- start gate (one tap unlocks audio on phones), then v1 boots ---------- */
const startEl=document.getElementById("start");
preload("cast");
let begun=false;
function begin(mode){
  if(begun) return; begun=true; document.body.classList.remove("hasopts"); MUSIC.gate(false);
  startEl.classList.add("hide"); setTimeout(()=>startEl.remove(),1100);
  MUSIC.init(); getCtx(); soundOn=true;          // v1's ghanti/conch ring through the same switch
  const r=loadResume();
  if(mode==="resume" && r){ homeTold=true; seenIntro=true; initAudio(); startLifeClock(); trail=r.trail||[]; go(r.fork); return; }
  boot();                                        // v1's own router: title, or the shared-web page
}
startEl.addEventListener("click",()=>{ if(!document.body.classList.contains("hasopts")) begin(); });
MUSIC.init(); MUSIC.gate(true); MUSIC.scene("lament"); try{ getCtx(); }catch(e){}
document.addEventListener("pointerdown",()=>{ if(!begun){ try{ getCtx(); }catch(e){} MUSIC.scene("lament"); } },{once:true});   // with choices on screen, only the buttons act
/* the spider: drops on a single silk thread, bounces as the silk catches, sways, climbs a little, drops again */
(function dropSpider(){
  if(reduce) return;
  const wrap=document.getElementById("drop"), silk=wrap.querySelector(".silk"), sp=wrap.querySelector(".dspider");
  sp.innerHTML=SPIDER_SVG;
  const H=()=>innerHeight;
  function shimmer(){ if(!MUSIC.isOn()) return; const ctx=getCtx(); if(!ctx||ctx.state!=="running") return;
    const t=ctx.currentTime, m=ctx.createGain(); m.connect(ctx.destination);
    m.gain.setValueAtTime(.0001,t); m.gain.exponentialRampToValueAtTime(.035,t+.04); m.gain.exponentialRampToValueAtTime(.0001,t+1.1);
    [2637,3136,3951].forEach((f,i)=>{ const o=ctx.createOscillator(); o.type="sine"; o.frequency.setValueAtTime(f,t+i*.05);
      o.frequency.exponentialRampToValueAtTime(f*.7,t+1.0); o.connect(m); o.start(t+i*.05); o.stop(t+1.15); }); }
  function tick(g){ if(!MUSIC.isOn()) return; const ctx=getCtx(); if(!ctx||ctx.state!=="running") return;
    const t=ctx.currentTime, n=Math.floor(ctx.sampleRate*.05), buf=ctx.createBuffer(1,n,ctx.sampleRate), d=buf.getChannelData(0);
    for(let i=0;i<n;i++) d[i]=(Math.random()*2-1)*Math.exp(-i/(n*.12));
    const src=ctx.createBufferSource(), bp=ctx.createBiquadFilter(), v=ctx.createGain(); src.buffer=buf; bp.type="bandpass"; bp.frequency.value=2400; bp.Q.value=4;
    v.gain.value=g||.12; src.connect(bp); bp.connect(v); v.connect(ctx.destination); src.start(t); }
  let Y=-90;                                                   // one value drives spider and silk together
  const put=y=>{ Y=y; sp.style.transform=`translateY(${y-6}px)`; silk.style.transform=`scaleY(${Math.max(0,y)})`; };
  const E={fall:t=>t*t*t, out:t=>1-Math.pow(1-t,3), io:t=>t<.5?4*t*t*t:1-Math.pow(-2*t+2,3)/2};
  const to=(y,ms,ease)=>new Promise(res=>{ const y0=Y, t0=performance.now(), f=E[ease]||E.io;
    (function st(now){ const k=Math.min(1,(now-t0)/ms); put(y0+(y-y0)*f(k)); if(k<1) requestAnimationFrame(st); else res(); })(t0); });
  async function life(){
    await pause(1300); if(!document.body.contains(wrap)) return;
    const low=Math.round(H()*0.21);
    put(-90); sp.style.opacity=1;
    shimmer(); await to(low+18, 950, "fall");                     // the fall
    tick(.14); await to(low-10, 260, "out"); await to(low+5, 240, "io"); await to(low, 300, "out");   // silk catches
    wrap.animate([{transform:"rotate(-2.2deg)"},{transform:"rotate(2.2deg)"}],{duration:3200,iterations:Infinity,direction:"alternate",easing:"ease-in-out"});
    while(document.body.contains(wrap)){
      await pause(5500+Math.random()*3000);
      await to(low-70, 1800, "io");                                  // climbs up its thread
      await pause(900);
      shimmer(); await to(low+12, 520, "fall"); tick(.08); await to(low, 380, "out");      // drops again
    }
  }
  life();
})();
/* the first screen offers Continue / Begin from the start / Start over, when there is something to continue */
(function startOptions(){
  const r=loadResume(), progress=foundCount()>0, box=document.getElementById("startopts");
  if(!r && !progress) return;
  const title=id=>STORY[id].scene.toLowerCase().replace(/(^|\s)\S/g,x=>x.toUpperCase());
  let html="";
  if(r) html+=`<button class="resume">&#8635;&ensp;CONTINUE YOUR WALK</button><div class="small">${title(r.fork)} · ${foundCount()} of ${TOTAL} Kavashas found</div>`;
  html+=`<button class="fresh">&#9654;&ensp;${r?"BEGIN FROM THE START":"BEGIN"}</button>`;
  if(!r) html+=`<div class="small">${foundCount()} of ${TOTAL} Kavashas found · life ${STATE.lives||1}</div>`;
  html+=`<button class="wipe">Start over completely</button>`;
  box.innerHTML=html; box.classList.add("on"); document.body.classList.add("hasopts");
  const stop=f=>ev=>{ ev.stopPropagation(); f(); };
  if(r) box.querySelector(".resume").onclick=stop(()=>begin("resume"));
  box.querySelector(".fresh").onclick=stop(()=>{ clearResume(); begin(); });
  const w=box.querySelector(".wipe"); let armed=null;
  w.onclick=stop(()=>{
    if(!armed){ w.classList.add("armed"); w.textContent="Tap again to erase all your lit strands, crowns and lives";
      armed=setTimeout(()=>{ armed=null; w.classList.remove("armed"); w.textContent="Start over completely"; },5000); return; }
    clearTimeout(armed); clearResume(); clearHeard(); try{ localStorage.removeItem(KEY); sessionStorage.removeItem("reborn_hint"); }catch(e){}
    STATE=loadState(); setHint(null); refreshMeta(); begin(); });
})();
</script></body></html>'''

if "function renderFork(" not in engine_js or "function boot(" not in engine_js:
    raise SystemExit("engine.js does not look like the v1 engine - rerun port_story.py")

HTML = (TMPL.replace("__ENGINECSS__", engine_css)
            .replace("__ENGINE__", engine_js)
            .replace("__IMG__", json.dumps(IMG))
            .replace("__HOME__", json.dumps(HOME, ensure_ascii=False))
            .replace("__SCENES__", json.dumps(SCENES, ensure_ascii=False))
            .replace("__SCREENS__", json.dumps(SCREENS))
            .replace("__FX__", json.dumps(ART_FX))
            .replace("__MUS__", json.dumps(MUS))
            .replace("__VO__", json.dumps(VO))
            .replace("__BUILD__", __import__("datetime").datetime.now(__import__("datetime").timezone.utc).strftime("%Y-%m-%d %H:%M UTC")))

# Force ASCII output (diacritics can never mojibake, whatever charset a host assumes):
# HTML entities in markup, CSS escapes in <style>, JS \u escapes (surrogate pairs for emoji) in <script>.
def js_escape(s):
    out = []
    for ch in s:
        o = ord(ch)
        if o < 128: out.append(ch)
        elif o <= 0xFFFF: out.append("\\u%04x" % o)
        else:
            o -= 0x10000; out.append("\\u%04x\\u%04x" % (0xD800 + (o >> 10), 0xDC00 + (o & 0x3FF)))
    return "".join(out)
def css_escape(s): return "".join(ch if ord(ch) < 128 else "\\%06x" % ord(ch) for ch in s)
parts = re.split(r"(<script>.*?</script>|<style>.*?</style>)", HTML, flags=re.S)
HTML = "".join(js_escape(p) if p.startswith("<script>") else css_escape(p) if p.startswith("<style>")
               else p.encode("ascii", "xmlcharrefreplace").decode("ascii") for p in parts)
open(OUT, "w", encoding="ascii").write(HTML)
print(f"{os.path.relpath(OUT, ROOT)}: {len(HTML)/1048576:.1f} MB | scenes {len(SCENES)} | art {len(used_img)} | "
      f"voice clips {len(used_vo)} | {'inline' if INLINE else 'media as files'}")
