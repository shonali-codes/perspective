# -*- coding: utf-8 -*-
"""
Kavasha Reborn - build.

Wraps the Reborn presentation (painted scenes, synced synthetic voice, scene
music, thought-bubble forks) around the 22-path STORY graph of kavasha.html.

  python3 port_story.py      # pull graph + engine code from ../../kavasha.html
  python3 gen_voice.py       # narrate new/changed lines -> vo/
  python3 build.py           # -> ../../kavasha-reborn.html (media as files, for GitHub Pages)
  python3 build.py --inline  # -> one self-contained file (data URIs), e.g. for an artifact preview

The branch/scoring logic is NOT re-implemented: engine.js is the engine's own
code (copied verbatim by port_story.py) and every verdict is recorded into the
same localStorage state ("kavasha_v4") exactly as kavasha.html records it, so a
path walked here lights up in kavasha.html's web, crowns and checkout.
"""
import base64, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))          # repo root (where the page is served)
INLINE = "--inline" in sys.argv
OUT = os.path.join(ROOT, "kavasha-reborn.html") if not INLINE else os.path.join(HERE, "kavasha-reborn.inline.html")
def P(*a): return os.path.join(HERE, *a)

imgs   = json.load(open(P("imgs.json")))
story  = json.load(open(P("story.json"), encoding="utf-8"))
script = json.load(open(P("script.json"), encoding="utf-8"))
engine_js = open(P("engine.js"), encoding="utf-8").read()
STORY, KAV = story["STORY"], {k["id"]: k for k in story["KAVASHAS"]}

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
def rel(path):  # URL relative to the page at the repo root
    return os.path.relpath(path, ROOT).replace(os.sep, "/")

# ------------------------------------------------------------------ presentation layer
# per node: (art, mood). Moods: lament, suspense, fury, veil, river.  (story logic lives in STORY)
PRESENT = {
  "fork1":("cast","suspense"),
  "f_accept":("begged","lament"), "b_freeze":("resigned","lament"), "b_fawn":("circle","lament"),
  "f_resist":("wrath","fury"), "b_fight":("rage","fury"), "b_flight":("hidden","veil"), "b_strike":("wrath","fury"),
  "f_win":("throne","fury"), "b_vengeful":("throne","fury"), "b_merciful":("throne","veil"), "b_humbled":("fallen","lament"),
  "f_unite":("exile","suspense"), "b_tyrant":("throne","fury"), "b_coll":("exile","suspense"), "rk_lenders":("rage","suspense"),
  "b_hunters":("river","river"), "f_return":("free","river"),
  "f_source":("exile","suspense"), "b_bypass":("split","veil"), "b_straight":("river","river"), "f_awe":("river","river"),
  "rk_freeze":("circle","lament"), "rk_fawn":("exile","lament"), "rk_fight":("rage","suspense"),
  "rk_flight":("hidden","veil"), "rk_bypass":("split","veil"),
  # verdicts
  "freeze":("resigned","lament"), "vengeful":("throne","fury"), "bitter_rubble":("fallen","lament"),
  "tyrant":("throne","fury"), "hunted_own":("rage","fury"), "fight":("rage","fury"), "bypass":("split","veil"),
  "fawn":("circle","lament"), "flight":("veiled","veil"), "merciful":("throne","veil"),
  "straight":("river","river"), "stay":("free","river"), "humbled":("river","river"),
  "lc_freeze":("free","river"), "lc_fawn":("river","river"), "lc_fight":("free","river"),
  "lc_flight":("river","river"), "lc_bypass":("free","river"),
  "coll_vanish":("cosmos","river"), "coll_home":("free","river"), "hunters":("river","river"),
  "hunted_penitent":("fallen","lament"),
}
DEFAULT_FORK, DEFAULT_LEAF = ("exile","suspense"), ("cosmos","river")
GLOW = {"fury":"b-em", "veil":"b-veil", "river":"b-ri", "lament":"b-la", "suspense":"b-la"}

# the cinematic prologue (third person, the slice's hand-written lines); then fork1 takes over
INTRO = [
  {"art":img("cast"), "mood":"lament", "lines":[
    {"t":"They called him the son of a slave.", "vo":vo("i0")},
    {"t":"Kavaṣa Ailūṣa — no Brahmin, they said. A gambler. Unclean.", "vo":vo("i1")},
    {"t":"On the banks of the Sarasvatī, the seers turned their backs,", "vo":vo("i2")},
    {"t":"and drove him from the fire they would not share.", "vo":vo("i3")}]},
  {"art":img("exile"), "mood":"lament", "lines":[
    {"t":"Into the desert they sent him, to die of thirst.", "vo":vo("i4")}]},
]

import re, html as H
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
    sc = script[nid]
    if n["type"] == "fork":
        lines = []
        for lid, s in sc["narr"]:
            t, cls = display(s); lines.append({"t": t, "vo": vo(lid), "cls": cls})
        q = None
        if "prompt" in sc:
            q = {"t": display(sc["prompt"][1])[0], "vo": vo(sc["prompt"][0])}
        choices = []
        for c in n["choices"]:
            dest = STORY[c["to"]]
            dmood = PRESENT.get(c["to"], DEFAULT_FORK if dest["type"] == "fork" else DEFAULT_LEAF)[1]
            choices.append({"t": c["t"], "to": c["to"], "silent": bool(c.get("silent")),
                            "cls": "b-cont" if c.get("silent") else GLOW.get(dmood, "b-la")})
        SCENES[nid] = {"type": "fork", "scene": n["scene"], "art": img(art), "mood": mood,
                       "beats": beats(lines), "q": q, "choices": choices}
    else:
        lines = [{"t": display(s)[0], "vo": vo(lid), "cls": ""} for lid, s in sc["ending"]]
        SCENES[nid] = {"type": "leaf", "id": n["id"], "title": n["title"], "art": img(art), "mood": mood,
                       "beats": beats(lines, 2), "why": n["why"], "own": n["own"], "cost": n["cost"],
                       "costText": n["costText"]}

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
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,400;0,500;0,600;1,400;1,500;1,600&family=Press+Start+2P&display=swap">
<style>
:root{--void:#0b0705;--ash:#1b1009;--ember:#ff7a33;--gold:#e8b863;--bone:#f3ead6;--river:#79cdc3;--mute:#b9a98f;color-scheme:dark;}
*{box-sizing:border-box}
html,body{height:100%;margin:0}
body{background:var(--void);color:var(--bone);font-family:"Cormorant Garamond",Georgia,serif;overflow:hidden;-webkit-font-smoothing:antialiased;}
#stage{position:fixed;inset:0;overflow:hidden;background:var(--void)}
.art{position:absolute;inset:-6%;background-size:cover;background-position:center 42%;opacity:0;transition:opacity 1.6s ease;will-change:transform,opacity}
.art.show{opacity:1}
@keyframes kb{0%{transform:scale(1.04) translate(0,0)}100%{transform:scale(1.14) translate(-1.5%,-2%)}}
.art.live{animation:kb 30s ease-out forwards}
#grade{position:absolute;inset:0;pointer-events:none;
  background:radial-gradient(130% 90% at 50% 34%, transparent 0 44%, rgba(11,7,5,.55) 78%, rgba(11,7,5,.92) 100%),
    linear-gradient(to bottom, rgba(11,7,5,.34) 0%, transparent 22% 50%, rgba(11,7,5,.78) 86%, rgba(11,7,5,.96) 100%);
  transition:background 1.2s ease}
#grade.inward{background:radial-gradient(120% 80% at 50% 40%, transparent 0 24%, rgba(11,7,5,.70) 66%, rgba(11,7,5,.95) 100%),
    linear-gradient(to bottom, rgba(11,7,5,.55), rgba(11,7,5,.55))}
#embers{position:absolute;inset:0;pointer-events:none;mix-blend-mode:screen;opacity:.9}
.brand{position:fixed;left:max(16px,env(safe-area-inset-left,0px));top:max(14px,env(safe-area-inset-top,0px));
  font-family:"Press Start 2P",monospace;font-size:10px;letter-spacing:1px;color:var(--gold);opacity:.6;z-index:30;
  text-shadow:0 1px 6px #000;user-select:none;line-height:1.9}
.brand a{color:var(--gold);text-decoration:none}
.brand .meta{display:block;font-size:8px;opacity:.85}
.sound{position:fixed;right:max(14px,env(safe-area-inset-right,0px));top:max(12px,env(safe-area-inset-top,0px));z-index:31;
  width:40px;height:40px;border-radius:50%;border:1px solid rgba(232,184,99,.28);background:rgba(11,7,5,.45);color:var(--gold);
  font-size:16px;cursor:pointer;opacity:.65;display:grid;place-items:center;backdrop-filter:blur(3px);transition:opacity .3s,transform .3s}
.sound:hover{opacity:1;transform:scale(1.06)}
#scenelabel{position:fixed;left:0;right:0;top:calc(64px + env(safe-area-inset-top,0px));z-index:19;text-align:center;
  font-family:"Press Start 2P",monospace;font-size:10px;letter-spacing:2px;color:var(--gold);opacity:0;transition:opacity 1s ease;
  text-shadow:0 1px 8px #000;pointer-events:none}
#scenelabel.in{opacity:.75}
#caption{position:fixed;left:0;right:0;bottom:0;z-index:20;
  padding:0 max(22px,env(safe-area-inset-left,0px)) calc(48px + env(safe-area-inset-bottom,0px));
  display:flex;flex-direction:column;align-items:center;text-align:center;transition:opacity .8s ease}
#lines{max-width:40ch;width:100%}
.ln{font-size:clamp(20px,5.2vw,30px);line-height:1.44;font-weight:500;letter-spacing:.2px;min-height:1.2em;color:var(--bone);
  text-shadow:0 2px 18px rgba(0,0,0,.95),0 0 2px rgba(0,0,0,.9);opacity:0;transform:translateY(8px);filter:blur(4px);margin:.1em 0;
  transition:opacity .6s ease, transform .6s ease, filter .6s ease}
.ln.in{opacity:1;transform:none;filter:none}
.ln.q{font-style:italic;color:var(--gold);font-size:clamp(21px,5.6vw,32px)}
.ln.accuse{font-style:italic;color:#ff9a63}
.ln.cursor::after{content:"\0020\2009";border-right:2px solid var(--gold);animation:blink 1s steps(1) infinite;margin-left:1px}
@keyframes blink{50%{border-color:transparent}}
#fork{position:fixed;inset:0;z-index:22;display:none;flex-direction:column;align-items:center;justify-content:flex-end;
  padding:0 16px calc(30px + env(safe-area-inset-bottom,0px));pointer-events:none}
#fork.on{display:flex}
#qwrap{position:absolute;top:12%;left:50%;transform:translateX(-50%);width:min(34ch,90%);text-align:center;opacity:0;transition:opacity 1.4s ease .2s}
#qwrap.in{opacity:1}
#qwrap .role{font-family:"Press Start 2P",monospace;font-size:8px;letter-spacing:2px;color:var(--river);opacity:.8;margin-bottom:.9em}
#qtext{font-style:italic;font-weight:500;font-size:clamp(20px,5.4vw,30px);color:var(--bone);text-shadow:0 2px 20px #000,0 0 3px #000}
#bubbles{display:flex;flex-direction:column;align-items:center;gap:clamp(10px,2.2vh,20px);width:100%;max-width:560px;pointer-events:auto;
  max-height:62vh;overflow-y:auto;padding:4px 0 6px}
.bub{position:relative;width:min(88%,470px);padding:16px 22px;border-radius:40px/44px;cursor:pointer;font-style:italic;
  font-size:clamp(15px,4.1vw,20px);line-height:1.34;text-align:center;color:var(--bone);flex:none;
  background:radial-gradient(130% 160% at 50% 18%, rgba(40,26,16,.62), rgba(14,9,6,.52));border:1px solid rgba(232,184,99,.28);
  box-shadow:0 0 0 1px rgba(0,0,0,.3) inset, 0 10px 40px rgba(0,0,0,.5), 0 0 34px -6px var(--glow,rgba(232,184,99,.4));
  backdrop-filter:blur(7px) saturate(1.1);-webkit-backdrop-filter:blur(7px) saturate(1.1);opacity:0;
  transform:translateY(60px) scale(.82);transition:box-shadow .4s, border-color .4s, transform .45s;text-shadow:0 1px 10px #000}
.bub::after{content:"";position:absolute;left:50%;bottom:-11px;width:9px;height:9px;border-radius:50%;transform:translateX(-50%);
  background:var(--glow,rgba(232,184,99,.5));box-shadow:0 14px 0 -3px var(--glow,rgba(232,184,99,.4));opacity:.7}
.bub.rise{animation:rise .9s cubic-bezier(.2,.8,.25,1) forwards, bob 5.5s ease-in-out infinite}
@keyframes rise{to{opacity:1;transform:translateY(0) scale(1)}}
@keyframes bob{0%,100%{margin-top:0}50%{margin-top:-7px}}
.bub:hover{border-color:var(--glow,var(--gold));box-shadow:0 10px 40px rgba(0,0,0,.5), 0 0 60px -6px var(--glow,var(--gold));transform:translateY(-3px) scale(1.03)}
.bub.chosen{animation:chosen 1.1s ease forwards}
@keyframes chosen{40%{transform:scale(1.08);box-shadow:0 0 90px -4px var(--glow,var(--gold))}100%{transform:scale(1.5);opacity:0;filter:blur(8px)}}
.bub.gone{animation:gone .7s ease forwards}
@keyframes gone{to{opacity:0;transform:translateY(50px) scale(.7);filter:blur(6px)}}
.b-em{--glow:rgba(255,122,51,.55)} .b-veil{--glow:rgba(150,120,150,.42)} .b-ri{--glow:rgba(121,205,195,.5)} .b-la{--glow:rgba(232,184,99,.42)}
.bub.b-cont{font-style:normal;font-family:"Press Start 2P",monospace;font-size:10px;letter-spacing:1px;line-height:1.8;color:var(--gold);
  --glow:rgba(232,184,99,.35);border-radius:6px;width:auto;max-width:88%}
.bub.b-cont::after{display:none}
/* verdict */
#end{position:fixed;inset:0;z-index:25;display:none;flex-direction:column;align-items:center;text-align:center;
  padding:calc(70px + env(safe-area-inset-top,0px)) 22px calc(40px + env(safe-area-inset-bottom,0px));gap:.35em;overflow-y:auto;
  background:linear-gradient(to bottom,rgba(11,7,5,.80),rgba(11,7,5,.88) 40%,rgba(11,7,5,.95));backdrop-filter:blur(2px)}
#end.on{display:flex;animation:fadein 1.4s ease}
@keyframes fadein{from{opacity:0}to{opacity:1}}
#end .vt{font-family:"Press Start 2P",monospace;font-size:clamp(11px,3vw,14px);letter-spacing:2px;line-height:1.8;color:var(--gold);margin:auto 0 .3em;text-shadow:0 2px 24px #000}
#end .ending{font-style:italic;font-size:clamp(19px,5vw,26px);line-height:1.45;max-width:36ch;color:var(--bone);margin:.2em 0 .5em;text-shadow:0 2px 18px #000}
#end .chips{display:flex;flex-wrap:wrap;gap:8px;justify-content:center;margin:.3em 0}
#end .chip{font-family:"Press Start 2P",monospace;font-size:8px;letter-spacing:1px;line-height:1.7;padding:7px 10px;border-radius:4px;
  border:1px solid rgba(232,184,99,.35);color:var(--gold);background:rgba(11,7,5,.55)}
#end .chip.owned{border-color:rgba(121,205,195,.6);color:var(--river)}
#end .why{max-width:42ch;font-size:clamp(15px,3.7vw,18px);line-height:1.55;color:var(--bone);opacity:.9;margin:.6em 0 0;text-align:left}
#end .trail{max-width:42ch;width:100%;text-align:left;margin:.8em 0 0;font-size:clamp(14px,3.4vw,16px);color:var(--mute)}
#end .trail .th{font-family:"Press Start 2P",monospace;font-size:7px;letter-spacing:1px;color:var(--mute);margin-bottom:.5em}
#end .trail ol{margin:0;padding-left:1.3em}#end .trail li{margin:.25em 0;font-style:italic}
#end .trail li.decisive{color:var(--gold)}
#end .strand{color:var(--river);font-size:clamp(15px,3.8vw,18px);margin-top:.9em}
#end .crown{margin-top:.6em;padding:12px 16px;border:1px solid var(--gold);border-radius:8px;max-width:42ch;background:rgba(11,7,5,.6)}
#end .crown b{font-family:"Press Start 2P",monospace;font-size:9px;letter-spacing:1px;color:var(--gold);line-height:1.8}
#end .crown p{margin:.4em 0 0;font-size:clamp(14px,3.5vw,17px);line-height:1.5;text-align:left}
#end .row{display:flex;flex-wrap:wrap;gap:10px;justify-content:center;margin:1.2em 0 auto}
.btnx{font-family:"Press Start 2P",monospace;font-size:9px;letter-spacing:1px;color:var(--void);background:var(--gold);
  border:none;border-radius:4px;padding:13px 16px;cursor:pointer;box-shadow:0 6px 24px -6px var(--gold);transition:transform .25s;text-decoration:none;display:inline-block}
.btnx.ghost{background:transparent;color:var(--gold);border:1px solid rgba(232,184,99,.45);box-shadow:none}
.btnx:hover{transform:translateY(-2px) scale(1.03)}
/* life clock veil (the Woven Path) */
#veil{position:fixed;inset:0;z-index:35;pointer-events:none;display:none}
#veil .vd{position:absolute;inset:0;background:#050302;opacity:0;transition:opacity .6s}
#veil svg{position:absolute;inset:0;width:100%;height:100%;opacity:0;transition:opacity .6s}
#veil .vr{position:absolute;inset:0;display:none;flex-direction:column;align-items:center;justify-content:center;gap:18px}
#veil .vr div{font-style:italic;font-size:clamp(22px,6vw,32px);color:var(--bone)}
/* start gate */
#start{position:fixed;inset:0;z-index:40;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:.2em;
  background:radial-gradient(120% 90% at 50% 30%, #241528 0%, #140d0b 55%, #0b0705 100%);cursor:pointer;text-align:center;padding:0 24px}
#start h1{font-family:"Cormorant Garamond",serif;font-weight:600;letter-spacing:4px;font-size:clamp(44px,13vw,86px);margin:0;color:var(--bone);text-shadow:0 2px 30px #000}
#start .sb{font-style:italic;color:var(--gold);opacity:.85;font-size:clamp(15px,4vw,20px);margin-top:-.1em}
#start .go{margin-top:2.2em;font-family:"Press Start 2P",monospace;font-size:10px;letter-spacing:2px;color:var(--mute);animation:pulse 2.2s ease-in-out infinite}
#start .pr{margin-top:1.4em;font-family:"Press Start 2P",monospace;font-size:8px;letter-spacing:1px;color:var(--gold);opacity:.6}
#start .cr{position:absolute;bottom:calc(18px + env(safe-area-inset-bottom,0px));left:0;right:0;font-size:13px;color:var(--mute);opacity:.75;padding:0 20px}
#start.hide{opacity:0;pointer-events:none;transition:opacity 1s ease}
@keyframes pulse{0%,100%{opacity:.3}50%{opacity:.75}}
@media (prefers-reduced-motion:reduce){.art.live{animation:none}.bub.rise{animation:none;opacity:1;transform:none}#embers{display:none}.ln.cursor::after{animation:none}#start .go{animation:none}}
</style></head><body>
<div id="stage">
  <div class="art" id="artA"></div>
  <div class="art" id="artB"></div>
  <canvas id="embers"></canvas>
  <div id="grade"></div>
</div>
<div class="brand"><a href="kavasha.html">KAVASHA</a><span class="meta" id="meta"></span></div>
<button class="sound" id="sound" aria-label="sound">&#9834;</button>
<div id="scenelabel"></div>
<div id="caption"><div id="lines"></div></div>
<div id="fork"><div id="qwrap"><div class="role">YOU ARE KAVASHA</div><div id="qtext"></div></div><div id="bubbles"></div></div>
<div id="end"></div>
<div id="veil"><div class="vd"></div>__VEILSVG__<div class="vr"><div>Time is up.</div><button class="btnx" id="reinc">&#9784; REINCARNATE?</button></div></div>
<div id="start">
  <h1>Kavasha</h1>
  <div class="sb">The thirst that would not die</div>
  <div class="go">&#9654;&ensp;TAP TO BEGIN</div>
  <div class="pr" id="progress"></div>
  <div class="cr">From the legend of Kavaṣa Ailūṣa (Aitareya Brāhmaṇa) &middot; the retelling that sparked it: India in Pixels &middot; a PERSPECTIVE piece</div>
</div>

<script>
__ENGINE__
</script>
<script>
const IMG = __IMG__, INTRO = __INTRO__, SCENES = __SCENES__, MUS = __MUS__, VO = __VO__;
const ART_ORDER = __ARTORDER__;

/* ---------- art ---------- */
const imgCache={};
function preload(key){ if(key && IMG[key] && !imgCache[key]){ const i=new Image(); i.src=IMG[key]; imgCache[key]=i; } }
function preloadAround(id){ const n=SCENES[id]; if(!n) return; preload(n.art);
  (n.choices||[]).forEach(c=>{ const d=SCENES[c.to]; if(d) preload(d.art); }); }
let layerTop=document.getElementById("artA"), layerBot=document.getElementById("artB"), curArt=null;
function showArt(key){
  if(key===curArt) return; curArt=key; preload(key);
  [layerTop,layerBot]=[layerBot,layerTop];
  layerTop.style.backgroundImage=`url(${IMG[key]})`;
  layerTop.classList.remove("live"); void layerTop.offsetWidth; layerTop.classList.add("show","live");
  layerBot.classList.remove("show");
}
const linesEl=document.getElementById("lines"), labelEl=document.getElementById("scenelabel");
const reduce=matchMedia("(prefers-reduced-motion:reduce)").matches;
const pause=ms=>new Promise(r=>setTimeout(r,ms));
function clearLines(){linesEl.innerHTML="";}
function setLabel(t){ labelEl.classList.remove("in"); if(!t) return; setTimeout(()=>{labelEl.textContent=t; labelEl.classList.add("in");},250); }
let skip=false, typing=false, curVO=null, runToken=0;

/* ---------- narration: typing paced to the spoken clip ---------- */
function stopVO(){ if(curVO){ try{curVO.pause();}catch(e){} curVO=null; MUSIC.duck(false);} }
function playVO(id){
  stopVO(); if(!id || !VO[id]) return null;
  try{ const a=new Audio(VO[id]); a.volume=1.0; curVO=a; MUSIC.duck(true);
    a.onended=()=>{ if(curVO===a){ curVO=null; MUSIC.duck(false);} };
    a.play().catch(()=>{ MUSIC.duck(false); }); return a; }catch(e){ MUSIC.duck(false); return null; }
}
function typeLine(obj, q){
  const text=obj.t, tok=runToken;
  return new Promise(res=>{
    const prev=linesEl.querySelector(".cursor"); if(prev) prev.classList.remove("cursor");
    const d=document.createElement("div"); d.className="ln"+(q?" q":"")+(obj.cls?" "+obj.cls:"")+" cursor";
    linesEl.appendChild(d); void d.offsetWidth; d.classList.add("in");
    skip=false; typing=true;
    let perChar=null; const a=playVO(obj.vo);
    if(a){ const setPace=()=>{ const dur=a.duration; if(dur&&isFinite(dur)) perChar=Math.max(24,(dur*1000*0.9)/text.length); };
      if(a.readyState>=1) setPace(); else a.addEventListener("loadedmetadata",setPace,{once:true}); }
    const done=()=>{ typing=false; res(); };
    if(reduce){ d.textContent=text; return done(); }
    let i=0;
    (function step(){
      if(tok!==runToken){ return done(); }
      if(skip){ d.textContent=text; skip=false; return done(); }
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
  const tok=runToken;
  for(const b of beats){
    clearLines(); await pause(500); if(tok!==runToken) return false;
    for(const ln of b){ await typeLine(ln,q); if(tok!==runToken) return false; await pause(800); if(tok!==runToken) return false; }
    await pause(300);
  }
  const cur=linesEl.querySelector(".cursor"); if(cur) cur.classList.remove("cursor");
  return tok===runToken;
}
document.getElementById("stage").addEventListener("click",()=>{ if(typing){ skip=true; stopVO(); } });
document.getElementById("caption").addEventListener("click",()=>{ if(typing){ skip=true; stopVO(); } });

/* ---------- topbar meta (engine state) ---------- */
function refreshMeta(){ document.getElementById("meta").textContent=`LIFE ${STATE.lives||1} · WEB ${String(foundCount()).padStart(2,"0")}/${TOTAL}`; }

/* ---------- the Woven Path: life clock + veil + reincarnation (engine rules: LIFE_MAX of fork-time) ---------- */
let lifeElapsed=0, onFork=false, timeUp=false, lastTick=Date.now(), currentFork=null;
const veil=document.getElementById("veil"), veilDark=veil.querySelector(".vd"), veilWeb=veil.querySelector("svg"), veilR=veil.querySelector(".vr");
setInterval(()=>{ const now=Date.now(), dt=(now-lastTick)/1000; lastTick=now;
  if(onFork && !timeUp){ lifeElapsed+=dt; if(lifeElapsed>=LIFE_MAX){ lifeElapsed=LIFE_MAX; timeUp=true; runToken++; stopVO(); } }
  updateVeil(); }, 300);
function updateVeil(){
  if(!onFork){ veil.style.display="none"; veil.style.pointerEvents="none"; return; }
  veil.style.display="block";
  const p=Math.min(1,lifeElapsed/LIFE_MAX), ep=Math.pow(p,1.8);
  if(timeUp){ veil.style.pointerEvents="auto"; veilR.style.display="flex"; veilWeb.style.opacity=".95"; veilDark.style.opacity=".92"; }
  else { veil.style.pointerEvents="none"; veilR.style.display="none"; veilWeb.style.opacity=(ep*0.9).toFixed(3); veilDark.style.opacity=(ep*0.82).toFixed(3); }
}
document.getElementById("reinc").addEventListener("click",ev=>{ ev.stopPropagation();
  lifeElapsed=0; timeUp=false; STATE.lives=(STATE.lives||1)+1; saveState(STATE); refreshMeta();
  veilR.style.display="none"; veilWeb.style.opacity="0"; veilDark.style.opacity="0";
  go(currentFork||"fork1"); });

/* ---------- flow ---------- */
const forkEl=document.getElementById("fork"), qwrap=document.getElementById("qwrap"), qEl=document.getElementById("qtext"), bubWrap=document.getElementById("bubbles"), endEl=document.getElementById("end");
let phase="intro", seenIntro=false;
function resetStage(){ runToken++; stopVO(); forkEl.classList.remove("on"); qwrap.classList.remove("in"); bubWrap.innerHTML="";
  endEl.classList.remove("on"); endEl.innerHTML=""; document.getElementById("caption").style.opacity=1; document.getElementById("grade").classList.remove("inward"); clearLines(); }

async function runIntro(){
  resetStage(); phase="intro"; onFork=false; setLabel(""); const tok=runToken;
  for(const b of INTRO){
    showArt(b.art); MUSIC.scene(b.mood); preload("cast");
    if(!await playBeats([b.lines])) return;
    await pause(400); if(tok!==runToken) return;
  }
  seenIntro=true; trail=[]; go("fork1");
}
function go(id){
  const n=SCENES[id]; if(!n) return startRun();
  if(n.type==="fork") return playFork(id);
  return playLeaf(id);
}
function startRun(){ trail=[]; if(!seenIntro) return runIntro(); go("fork1"); }

async function playFork(id){
  resetStage(); const n=SCENES[id], tok=runToken; phase="story"; currentFork=id; onFork=true;
  preloadAround(id); showArt(n.art); MUSIC.scene(n.mood); setLabel(n.scene);
  if(!await playBeats(n.beats,false)) return;
  await pause(500); if(tok!==runToken) return;
  // the fork
  phase="fork"; document.getElementById("caption").style.opacity=0; document.getElementById("grade").classList.add("inward");
  forkEl.classList.add("on");
  if(n.q){ qEl.textContent=n.q.t; qwrap.style.display=""; setTimeout(()=>qwrap.classList.add("in"),120); playVO(n.q.vo); }
  else { qwrap.style.display="none"; }
  const choices = n.choices.length>1 ? shuffle(n.choices) : n.choices;
  choices.forEach((c,idx)=>{
    const b=document.createElement("div"); b.className="bub "+c.cls;
    b.textContent = c.silent ? c.t : "“"+c.t+"”";
    bubWrap.appendChild(b);
    setTimeout(()=>{ if(tok===runToken) b.classList.add("rise"); }, (n.q?1400:500) + idx*560);
    b.addEventListener("click",ev=>{ ev.stopPropagation(); choose(c,b,tok); });
  });
}
async function choose(c,b,tok){
  if(phase!=="fork" || tok!==runToken || timeUp) return; phase="chosen";
  if(!c.silent) trail.push(c.t);
  [...bubWrap.children].forEach(x=>{ if(x!==b){x.classList.remove("rise"); x.classList.add("gone");} });
  b.classList.remove("rise"); b.classList.add("chosen"); qwrap.classList.remove("in"); stopVO();
  await pause(1050); if(tok!==runToken) return;
  go(c.to);
}

/* ---------- verdict: recorded exactly as kavasha.html's renderLeaf records it ---------- */
async function playLeaf(id){
  resetStage(); const n=SCENES[id], tok=runToken; phase="leaf"; onFork=false; currentLeaf=id; updateVeil();
  STATE.attempts += 1;
  let newly=false;
  if(!STATE.found[id]){ STATE.found[id]={attempt:STATE.attempts}; newly=true; }
  const meta = kmeta(id);
  const st = meta.stage;
  const stageJustDone = newly && stageComplete(st);
  const prevC = STATE.crowns||{}; const nowC = computeCrowns();
  const earned = ["ascending","discerning","king"].filter(t=>nowC[t] && !prevC[t]);
  STATE.crowns = nowC; saveState(STATE); refreshMeta();
  const myTrail = trail.slice();

  showArt(n.art); MUSIC.scene(n.mood); setLabel(meta.nm);
  if(newly && !earned.length) ringGhanti();
  if(!await playBeats(n.beats,true)) return;
  await pause(600); if(tok!==runToken) return;
  labelEl.classList.remove("in"); labelEl.textContent="";
  document.getElementById("caption").style.transition="none"; document.getElementById("caption").style.opacity=0; clearLines();
  requestAnimationFrame(()=>{ document.getElementById("caption").style.transition=""; });
  const rung = OWN_RUNGS.find(r=>r.key===n.own);
  const trailHtml = myTrail.map((t,i)=>`<li class="${i===myTrail.length-1?"decisive":""}">“${t}”</li>`).join("");
  let crowns = earned.map(t=>{ const c=CROWN_META[t]; return `<div class="crown"><b>${c.glyph} ${c.title} — a crown earned ${c.glyph}</b><p>${c.line}</p></div>`; }).join("");
  if(stageJustDone){ const sm=STAGE_META[st];
    crowns += `<div class="crown"><b>◆ ALL ${stageNodes(st).length} FACES OF ${sm.name} LIT</b><p>${STAGE_LESSON[st]}</p></div>`; }
  endEl.innerHTML = `
    <div class="vt">${meta.glyph} ${n.title}</div>
    <div class="ending">${n.beats.flat().map(l=>l.t).join(" ")}</div>
    <div class="chips"><span class="chip ${n.own==="owned"?"owned":""}">${rung?rung.label:n.own}</span><span class="chip">COST · ${n.costText}</span></div>
    <p class="why">${n.why}</p>
    ${myTrail.length?`<div class="trail"><div class="th">THE PATH YOU CHOSE — the deciding word is lit</div><ol>${trailHtml}</ol></div>`:""}
    <div class="strand">${newly?`✦ New Kavasha — ${foundCount()} of ${TOTAL} strands lit ✦`:`You have met this Kavasha before (first found on attempt ${STATE.found[id].attempt}).`}</div>
    ${crowns}
    <div class="row">
      <button class="btnx" id="again">&#8634; WALK ANOTHER PATH</button>
      <a class="btnx ghost" href="kavasha.html">THE WEB ${String(foundCount()).padStart(2,"0")}/${TOTAL} &#9658;</a>
      <a class="btnx ghost" href="index.html">&#8962; PERSPECTIVE</a>
    </div>`;
  endEl.classList.add("on"); endEl.scrollTop=0;
  document.getElementById("again").addEventListener("click",ev=>{ev.stopPropagation(); startRun();});
  if(earned.length) ringConch();
}

/* ---------- embers ---------- */
const cv=document.getElementById("embers"), cx=cv.getContext("2d"); let W,H,parts=[];
function sz(){W=cv.width=innerWidth*devicePixelRatio; H=cv.height=innerHeight*devicePixelRatio;}
function mkP(){return{x:Math.random()*W, y:H+Math.random()*40*devicePixelRatio, r:(.6+Math.random()*1.9)*devicePixelRatio,
  s:(.3+Math.random()*.9)*devicePixelRatio, d:(Math.random()-.5)*.4*devicePixelRatio, a:.15+Math.random()*.55, h:18+Math.random()*26};}
function loop(){
  cx.clearRect(0,0,W,H);
  if(parts.length<70 && Math.random()<.5) parts.push(mkP());
  for(let i=parts.length-1;i>=0;i--){const p=parts[i]; p.y-=p.s; p.x+=p.d+Math.sin(p.y*.01)*.3; p.a-=.0016;
    if(p.y<-10||p.a<=0){parts.splice(i,1);continue;}
    cx.beginPath(); cx.arc(p.x,p.y,p.r,0,7); cx.fillStyle=`hsla(${p.h},90%,60%,${p.a})`;
    cx.shadowBlur=8*devicePixelRatio; cx.shadowColor=`hsla(${p.h},90%,55%,${p.a})`; cx.fill();}
  requestAnimationFrame(loop);
}
if(!reduce){ sz(); addEventListener("resize",sz); loop(); } else { cv.style.display="none"; }

/* ---------- music: pre-rendered loops, crossfaded per scene ---------- */
const MUSIC=(function(){
  const TARGET={lament:.5,suspense:.42,fury:.62,veil:.4,river:.5};
  const el={}, on={v:true}; let cur=null, ducked=false;
  function fade(a,to,ms,cb){ if(!a) return; const from=a.volume, t0=performance.now();
    (function st(now){ const k=Math.min(1,(now-t0)/ms); a.volume=Math.max(0,Math.min(1,from+(to-from)*k));
      if(k<1) requestAnimationFrame(st); else if(cb) cb(); })(t0); }
  function level(m){ return (on.v? TARGET[m]:0) * (ducked?0.45:1); }
  return {
    init(){ for(const m in MUS){ const a=new Audio(MUS[m]); a.loop=true; a.volume=0; a.preload="auto"; el[m]=a; } },
    scene(m){ if(!el[m]) return; const prev=cur; cur=m; const a=el[m];
      a.play().catch(()=>{}); fade(a, level(m), 1300);
      if(prev&&prev!==m){ const p=el[prev]; fade(p,0,1300,()=>{try{p.pause();}catch(e){}}); } },
    duck(on_){ ducked=on_; if(cur) fade(el[cur], level(cur), 350); },
    toggle(){ on.v=!on.v; if(cur) fade(el[cur], level(cur), 300); if(curVO) curVO.muted=!on.v; return on.v; },
    isOn(){ return on.v; }
  };
})();
document.getElementById("sound").addEventListener("click",ev=>{ev.stopPropagation();
  const on=MUSIC.toggle(); ev.currentTarget.innerHTML=on?"♪":"✕"; ev.currentTarget.style.opacity=on?"":"1";});

/* ---------- ghanti (new strand) + conch (crown): same voicing as kavasha.html ---------- */
let audioCtx=null;
function getCtx(){ try{ if(!audioCtx){ const AC=window.AudioContext||window.webkitAudioContext; if(AC) audioCtx=new AC(); } if(audioCtx&&audioCtx.state==="suspended") audioCtx.resume(); }catch(e){} return audioCtx; }
function ringGhanti(){ if(!MUSIC.isOn()) return; const ctx=getCtx(); if(!ctx) return;
  try{ const now=ctx.currentTime; const master=ctx.createGain(); master.connect(ctx.destination);
    master.gain.setValueAtTime(0.0001, now); master.gain.exponentialRampToValueAtTime(0.45, now+0.012); master.gain.exponentialRampToValueAtTime(0.0001, now+3.4);
    const base=548; [[1,1],[2.01,0.6],[2.77,0.42],[3.94,0.26],[5.4,0.16]].forEach(([f,g])=>{
      const o=ctx.createOscillator(); o.type="triangle"; o.frequency.value=base*f; const gg=ctx.createGain(); gg.gain.value=g; o.connect(gg); gg.connect(master); o.start(now); o.stop(now+3.4); });
  }catch(e){} }
function ringConch(){ if(!MUSIC.isOn()) return; const ctx=getCtx(); if(!ctx) return;
  try{ const now=ctx.currentTime, dur=3.3; const master=ctx.createGain(); master.connect(ctx.destination);
    master.gain.setValueAtTime(0.0001, now); master.gain.exponentialRampToValueAtTime(0.5, now+0.5);
    master.gain.setValueAtTime(0.5, now+2.1); master.gain.exponentialRampToValueAtTime(0.0001, now+dur);
    const f0=300;
    [[1,0.5],[2,0.32],[3,0.2],[4,0.12],[5,0.07]].forEach(([h,g])=>{
      const o=ctx.createOscillator(); o.type="sawtooth";
      o.frequency.setValueAtTime(f0*h*0.955, now); o.frequency.linearRampToValueAtTime(f0*h, now+0.6);
      const lfo=ctx.createOscillator(); lfo.frequency.value=5.5; const lg=ctx.createGain(); lg.gain.value=f0*h*0.012; lfo.connect(lg); lg.connect(o.frequency); lfo.start(now); lfo.stop(now+dur);
      const lp=ctx.createBiquadFilter(); lp.type="lowpass"; lp.frequency.value=2200;
      const g1=ctx.createGain(); g1.gain.value=g; o.connect(lp); lp.connect(g1); g1.connect(master); o.start(now); o.stop(now+dur); });
  }catch(e){} }

/* ---------- start gate (one tap unlocks audio on phones) ---------- */
const startEl=document.getElementById("start");
refreshMeta();
document.getElementById("progress").textContent = foundCount() ? `${foundCount()} OF ${TOTAL} KAVASHAS FOUND · LIFE ${STATE.lives||1}` : `${TOTAL} LIVES WAIT IN THE SAND`;
ART_ORDER.forEach(preload);
function begin(){
  startEl.classList.add("hide"); setTimeout(()=>startEl.remove(),1100);
  getCtx(); MUSIC.init(); MUSIC.scene("lament");
  startRun();
}
startEl.addEventListener("click",begin,{once:true});
</script></body></html>'''

# veil web: same geometry as kavasha.html's veilWebSVG()
def veil_svg():
    import math
    C = 50; s = ""
    for r in [10, 20, 30, 41, 53, 67]:
        pts = " ".join(f"{C+math.cos(math.radians(a-90))*r:.1f},{C+math.sin(math.radians(a-90))*r:.1f}" for a in range(0, 360, 20))
        s += f'<polygon points="{pts}" fill="none" stroke="#d9a441" stroke-width="0.32" opacity="0.55"/>'
    for a in range(0, 360, 20):
        g = math.radians(a - 90)
        s += f'<line x1="{C}" y1="{C}" x2="{C+math.cos(g)*72:.1f}" y2="{C+math.sin(g)*72:.1f}" stroke="#d9a441" stroke-width="0.32" opacity="0.42"/>'
    return f'<svg viewBox="0 0 100 100" preserveAspectRatio="xMidYMid slice" xmlns="http://www.w3.org/2000/svg">{s}</svg>'

if "const app = document.getElementById" in engine_js:
    pass  # harmless here: kavasha.html's #app does not exist in this page, the engine code never touches it at load

HTML = (TMPL.replace("__ENGINE__", engine_js)
            .replace("__VEILSVG__", veil_svg())
            .replace("__IMG__", json.dumps(IMG))
            .replace("__INTRO__", json.dumps(INTRO, ensure_ascii=False))
            .replace("__SCENES__", json.dumps(SCENES, ensure_ascii=False))
            .replace("__MUS__", json.dumps(MUS))
            .replace("__VO__", json.dumps(VO))
            .replace("__ARTORDER__", json.dumps(["cast", "exile"])))
# Force ASCII output (diacritics can never mojibake, whatever charset a host assumes):
# HTML entities in markup, JS \u escapes (surrogate pairs for emoji) inside <script>.
def js_escape(s):
    out = []
    for ch in s:
        o = ord(ch)
        if o < 128: out.append(ch)
        elif o <= 0xFFFF: out.append("\\u%04x" % o)
        else:
            o -= 0x10000; out.append("\\u%04x\\u%04x" % (0xD800 + (o >> 10), 0xDC00 + (o & 0x3FF)))
    return "".join(out)
parts = re.split(r"(<script>.*?</script>)", HTML, flags=re.S)
HTML = "".join(js_escape(p) if p.startswith("<script>") else p.encode("ascii", "xmlcharrefreplace").decode("ascii") for p in parts)
open(OUT, "w", encoding="ascii").write(HTML)
print(f"{os.path.relpath(OUT, ROOT)}: {len(HTML)/1048576:.1f} MB | scenes {len(SCENES)} | art {len(used_img)} | voice clips {len(used_vo)} | {'inline' if INLINE else 'media as files'}")
