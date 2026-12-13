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
# v1's own screens (title, web, stage faces, crowns, meet/checkout): painting + mood behind them
SCREENS = {"title": ("cast", "lament"), "web": ("cosmos", "veil"), "stage": ("cosmos", "veil"),
           "crown": ("cosmos", "river"), "meet": ("cosmos", "veil")}
DEFAULT_FORK, DEFAULT_LEAF = ("exile","suspense"), ("cosmos","river")
GLOW = {"fury":"b-em", "veil":"b-veil", "river":"b-ri", "lament":"b-la", "suspense":"b-la"}

# the run's cinematic prologue (third person, the slice's hand-written lines); then fork1 takes over
INTRO = [
  {"art":img("cast"), "mood":"lament", "lines":[
    {"t":"They called him the son of a slave.", "vo":vo("i0")},
    {"t":"Kavaṣa Ailūṣa — no Brahmin, they said. A gambler. Unclean.", "vo":vo("i1")},
    {"t":"On the banks of the Sarasvatī, the seers turned their backs,", "vo":vo("i2")},
    {"t":"and drove him from the fire they would not share.", "vo":vo("i3")}]},
  {"art":img("exile"), "mood":"lament", "lines":[
    {"t":"Into the desert they sent him, to die of thirst.", "vo":vo("i4")}]},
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
.art.live{animation:kb 30s ease-out forwards}
#grade{position:absolute;inset:0;pointer-events:none;
  background:radial-gradient(130% 90% at 50% 34%, transparent 0 44%, rgba(11,7,5,.55) 78%, rgba(11,7,5,.92) 100%),
    linear-gradient(to bottom, rgba(11,7,5,.34) 0%, transparent 22% 50%, rgba(11,7,5,.78) 86%, rgba(11,7,5,.96) 100%);
  transition:background 1.2s ease}
#grade.inward{background:radial-gradient(120% 80% at 50% 40%, transparent 0 24%, rgba(11,7,5,.70) 66%, rgba(11,7,5,.95) 100%),
    linear-gradient(to bottom, rgba(11,7,5,.55), rgba(11,7,5,.55))}
#grade.panel{background:linear-gradient(to bottom, rgba(11,7,5,.80), rgba(11,7,5,.88) 40%, rgba(11,7,5,.94))}
#embers{position:absolute;inset:0;pointer-events:none;mix-blend-mode:screen;opacity:.9}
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
#lines{max-width:40ch;width:100%}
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
  max-height:62vh;overflow-y:auto;padding:4px 0 6px}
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

/* start gate */
#start{position:fixed;inset:0;z-index:40;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:.2em;
  background:radial-gradient(120% 90% at 50% 30%, #241528 0%, #140d0b 55%, #0b0705 100%);cursor:pointer;text-align:center;padding:0 24px}
#start h1{font-family:"Cinzel",serif;font-weight:600;letter-spacing:.16em;font-size:clamp(40px,12vw,78px);margin:0;color:var(--bone);text-shadow:0 2px 30px #000}
#start .sb{font-family:"Cormorant Garamond",serif;font-style:italic;color:var(--ink);opacity:.85;font-size:clamp(17px,4.4vw,22px);margin-top:.2em}
#start .go{margin-top:2.2em;font-family:"Cinzel",serif;font-size:13px;letter-spacing:.22em;color:var(--mute);animation:pulse 2.2s ease-in-out infinite}
#start .build{position:absolute;bottom:calc(14px + env(safe-area-inset-bottom,0px));left:0;right:0;font-family:"Cinzel",serif;font-size:11px;letter-spacing:.12em;color:var(--mute);opacity:.45}
#start.hide{opacity:0;pointer-events:none;transition:opacity 1s ease}
@keyframes pulse{0%,100%{opacity:.3}50%{opacity:.75}}
@media (prefers-reduced-motion:reduce){.art.live{animation:none}.bub.rise{animation:none;opacity:1;transform:none}#embers{display:none}.ln.cursor::after{animation:none}#start .go{animation:none}}
</style></head><body class="cine">
<div id="stage">
  <div class="art" id="artA"></div>
  <div class="art" id="artB"></div>
  <canvas id="embers"></canvas>
  <div id="grade"></div>
</div>
<div class="hud" id="hud"><span>KAVASHA</span><span class="meta" id="meta"></span></div>
<button class="sound" id="sound" aria-label="sound">&#9834;</button>
<div id="scenelabel"></div>
<div id="caption"><div id="lines"></div></div>
<div id="fork"><div id="qwrap"><div class="role">YOU ARE KAVASHA</div><div id="qtext"></div></div><div id="bubbles"></div></div>
<div id="panel"><div class="wrap" id="app"></div></div>
<audio id="aud-shloka" loop></audio>
<div id="start">
  <h1>KAVASHA</h1>
  <div class="sb">The thirst that would not die</div>
  <div class="go">&#9654;&ensp;TAP TO BEGIN</div>
  <div class="build">build __BUILD__</div>
</div>

<script>
/* ===== v1 engine, verbatim (kavasha.html) ===== */
__ENGINE__
</script>
<script>
/* ===== Reborn: presentation layer over the v1 engine ===== */
const IMG = __IMG__, INTRO = __INTRO__, SCENES = __SCENES__, SCREENS = __SCREENS__, MUS = __MUS__, VO = __VO__;

/* ---------- art ---------- */
const imgCache={};
function preload(key){ if(key && IMG[key] && !imgCache[key]){ const i=new Image(); i.src=IMG[key]; imgCache[key]=i; } }
function preloadNext(id){ const n=STORY[id]; if(n && n.choices) n.choices.forEach(c=>{ const d=SCENES[c.to]; if(d) preload(d.art); }); }
let layerTop=document.getElementById("artA"), layerBot=document.getElementById("artB"), curArt=null;
function showArt(key){
  if(!key || key===curArt) return; curArt=key; preload(key);
  [layerTop,layerBot]=[layerBot,layerTop];
  layerTop.style.backgroundImage=`url(${IMG[key]})`;
  layerTop.classList.remove("live"); void layerTop.offsetWidth; layerTop.classList.add("show","live");
  layerBot.classList.remove("show");
}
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
function tapSkip(){ if(typing){ skip=true; stopVO(); } }
document.getElementById("stage").addEventListener("click",tapSkip);
document.getElementById("caption").addEventListener("click",tapSkip);
// the v1 life clock may run out mid-scene: stop the scene so the veil owns the screen
setInterval(()=>{ if(timeUp && document.body.classList.contains("cine") && (typing||curVO||phase==="fork")){ runToken++; stopVO(); typing=false; phase="veil"; } }, 300);

/* ---------- switching between the cinematic layer and v1's screens ---------- */
const forkEl=document.getElementById("fork"), qwrap=document.getElementById("qwrap"), qEl=document.getElementById("qtext"), bubWrap=document.getElementById("bubbles");
let phase="", seenIntro=false;
function refreshMeta(){ document.getElementById("meta").textContent=`LIFE ${STATE.lives||1} · WEB ${String(foundCount()).padStart(2,"0")}/${TOTAL}`; }
function resetCinema(){ runToken++; stopVO(); typing=false; forkEl.classList.remove("on"); qwrap.classList.remove("in"); bubWrap.innerHTML="";
  document.getElementById("caption").style.opacity=1; gradeEl.classList.remove("inward"); clearLines(); setLabel(""); }
function cinema(){ resetCinema(); document.body.classList.add("cine"); gradeEl.classList.remove("panel"); refreshMeta(); window.scrollTo(0,0); }
function panel(art, mood){ resetCinema(); document.body.classList.remove("cine"); gradeEl.classList.add("panel"); showArt(art); MUSIC.scene(mood); }
document.getElementById("hud").addEventListener("click",ev=>{ ev.stopPropagation(); go("web"); });

/* ---------- v1's own screens: same functions, same text, shown as panels over the painting ---------- */
const V1 = { renderTitle, renderLeaf, renderWeb, renderStageCompare, renderCrown, renderMeet };
renderTitle        = function(){ panel(...SCREENS.title); V1.renderTitle(); };
renderWeb          = function(){ panel(...SCREENS.web);   V1.renderWeb(); };
renderStageCompare = function(s){ panel(...SCREENS.stage); V1.renderStageCompare(s); };
renderCrown        = function(t){ panel(...SCREENS.crown); V1.renderCrown(t); };
renderMeet         = function(c){ panel(...SCREENS.meet);  V1.renderMeet(c); };

/* ---------- the fork: v1's screen state, Reborn's cinematic scene ---------- */
renderFork = async function(id){
  const n=STORY[id], sc=SCENES[id];
  lastKind="story"; lastView=id; onFork=true; currentFork=id; audioForScreen(); updateVeil();   // as v1's renderFork
  cinema(); const tok=runToken;
  if(id==="fork1" && !seenIntro){                       // the run's prologue, once per visit
    onFork=false; updateVeil(); phase="intro";
    for(const b of INTRO){ showArt(b.art); MUSIC.scene(b.mood); preload(sc.art);
      if(!await playBeats([b.lines])) return; await pause(400); if(tok!==runToken) return; }
    seenIntro=true; onFork=true; updateVeil();
  }
  phase="story"; preloadNext(id); showArt(sc.art); MUSIC.scene(sc.mood); setLabel(n.scene);
  if(!await playBeats(sc.beats,false)) return;
  await pause(500); if(tok!==runToken) return;
  phase="fork"; document.getElementById("caption").style.opacity=0; gradeEl.classList.add("inward"); forkEl.classList.add("on");
  if(sc.q){ qEl.textContent=sc.q.t; qwrap.style.display=""; setTimeout(()=>qwrap.classList.add("in"),120); playVO(sc.q.vo); }
  else qwrap.style.display="none";
  const order = n.choices.map((c,i)=>i); const shown = n.choices.length>1 ? shuffle(order) : order;   // v1 shuffles too
  shown.forEach((ci,idx)=>{ const c=n.choices[ci];
    const b=document.createElement("div"); b.className="bub "+sc.glow[ci];
    b.textContent = c.silent ? c.t : "“"+c.t+"”";
    bubWrap.appendChild(b);
    setTimeout(()=>{ if(tok===runToken) b.classList.add("rise"); }, (sc.q?1400:500) + idx*560);
    b.addEventListener("click",async ev=>{ ev.stopPropagation();
      if(phase!=="fork" || tok!==runToken || timeUp) return; phase="chosen";
      [...bubWrap.children].forEach(x=>{ if(x!==b){x.classList.remove("rise"); x.classList.add("gone");} });
      b.classList.remove("rise"); b.classList.add("chosen"); qwrap.classList.remove("in"); stopVO();
      await pause(1050); if(tok!==runToken) return;
      if(!c.silent) trail.push(c.t); go(c.to);                                                       // as v1's renderFork
    });
  });
  maybeSpider(0.22);
};

/* ---------- the verdict: narrated ending, then v1's own result screen (which records the path) ---------- */
renderLeaf = async function(id){
  const sc=SCENES[id]; onFork=false; hideVeil();
  cinema(); const tok=runToken; phase="leaf";
  showArt(sc.art); MUSIC.scene(sc.mood); setLabel(kmeta(id).nm);
  const ok = await playBeats(sc.beats,true);
  if(tok!==runToken && !ok) return;
  await pause(700); if(tok!==runToken) return;
  panel(sc.art, sc.mood); V1.renderLeaf(id); refreshMeta();
};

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

/* ---------- music: scene loops, crossfaded; one switch for score + voice + v1's bells ---------- */
const MUSIC=(function(){
  const TARGET={lament:.55,suspense:.45,fury:.6,veil:.45,river:.55};
  const el={}, on={v:true}; let cur=null, ducked=false, ready=false;
  function fade(a,to,ms,cb){ if(!a) return; const from=a.volume, t0=performance.now();
    (function st(now){ const k=Math.min(1,(now-t0)/ms); a.volume=Math.max(0,Math.min(1,from+(to-from)*k));
      if(k<1) requestAnimationFrame(st); else if(cb) cb(); })(t0); }
  function level(m){ return (on.v? TARGET[m]:0) * (ducked?0.35:1); }
  return {
    init(){ if(ready) return; ready=true; for(const m in MUS){ const a=new Audio(MUS[m]); a.loop=true; a.volume=0; a.preload="auto"; el[m]=a; } },
    scene(m){ if(!ready || !el[m]) return; const prev=cur; cur=m; const a=el[m];
      a.play().catch(()=>{}); fade(a, level(m), 1300);
      if(prev&&prev!==m){ const p=el[prev]; fade(p,0,1300,()=>{try{p.pause();}catch(e){}}); } },
    duck(on_){ ducked=on_; if(cur) fade(el[cur], level(cur), 350); },
    toggle(){ on.v=!on.v; soundOn=on.v; if(cur) fade(el[cur], level(cur), 300); if(!on.v) stopVO(); return on.v; },
    isOn(){ return on.v; }
  };
})();
document.getElementById("sound").addEventListener("click",ev=>{ev.stopPropagation();
  const on=MUSIC.toggle(); ev.currentTarget.innerHTML=on?"♪":"✕"; ev.currentTarget.style.opacity=on?"":"1";});

/* ---------- start gate (one tap unlocks audio on phones), then v1 boots ---------- */
const startEl=document.getElementById("start");
preload("cast");
function begin(){
  startEl.classList.add("hide"); setTimeout(()=>startEl.remove(),1100);
  MUSIC.init(); getCtx(); soundOn=true;          // v1's ghanti/conch ring through the same switch
  boot();                                        // v1's own router: title, or the shared-web page
}
startEl.addEventListener("click",begin,{once:true});
</script></body></html>'''

if "function renderFork(" not in engine_js or "function boot(" not in engine_js:
    raise SystemExit("engine.js does not look like the v1 engine - rerun port_story.py")

HTML = (TMPL.replace("__ENGINECSS__", engine_css)
            .replace("__ENGINE__", engine_js)
            .replace("__IMG__", json.dumps(IMG))
            .replace("__INTRO__", json.dumps(INTRO, ensure_ascii=False))
            .replace("__SCENES__", json.dumps(SCENES, ensure_ascii=False))
            .replace("__SCREENS__", json.dumps(SCREENS))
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
