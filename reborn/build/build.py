# -*- coding: utf-8 -*-
import json, base64, os
imgs = json.load(open("imgs.json"))
def durl(path, mime):
    return "data:%s;base64,%s" % (mime, base64.b64encode(open(path,"rb").read()).decode())
MUS = {m: durl(f"audio/{m}.mp3","audio/mpeg") for m in ["lament","suspense","fury","veil","river"]}
VO  = {v: durl(f"vo/{v}.mp3","audio/mpeg") for v in ["i0","i1","i2","i3","i4","i5","q","e0","e1","v0","v1","r0","r1"]}

INTRO = [
  {"art":"cast","mood":"lament","lines":[
    {"t":"They called him the son of a slave.","vo":VO["i0"]},
    {"t":"Kavaṣa Ailūṣa — no Brahmin, they said. A gambler. Unclean.","vo":VO["i1"]},
    {"t":"On the banks of the Sarasvatī, the seers turned their backs,","vo":VO["i2"]},
    {"t":"and drove him from the fire they would not share.","vo":VO["i3"]}
  ]},
  {"art":"exile","mood":"lament","lines":[
    {"t":"Into the desert they sent him, to die of thirst.","vo":VO["i4"]},
    {"t":"Behind him, the river — forbidden. Ahead — only sand.","vo":VO["i5"]}
  ]}
]
FORK = {
  "art":"exile","mood":"suspense","qvo":VO["q"],
  "q":"The sand burns. His throat is dry.<br>What rises in him now?",
  "choices":[
    {"cls":"b-em","mood":"fury","thought":"“I know what I am — and it is not what they say.”",
      "art":"wrath","pay":[{"t":"The fire in him rose to meet the fire they lit.","vo":VO["e0"]},{"t":"He would answer. He would be heard.","vo":VO["e1"]}]},
    {"cls":"b-veil","mood":"veil","thought":"“Perhaps these learned men see something I am meant to learn.”",
      "art":"veiled","pay":[{"t":"He took their robes. He learned their words.","vo":VO["v0"]},{"t":"And hid his own face in their crowd.","vo":VO["v1"]}]},
    {"cls":"b-ri","mood":"river","thought":"“I did not come for their fire. I came because I was thirsty.”",
      "art":"river","pay":[{"t":"He did not argue. He sang — to the Waters.","vo":VO["r0"]},{"t":"And the Sarasvatī, they say, followed him into the desert.","vo":VO["r1"]}]}
  ]
}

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
  font-family:"Press Start 2P",monospace;font-size:10px;letter-spacing:1px;color:var(--gold);opacity:.5;z-index:30;
  text-shadow:0 1px 6px #000;user-select:none;pointer-events:none}
.sound{position:fixed;right:max(14px,env(safe-area-inset-right,0px));top:max(12px,env(safe-area-inset-top,0px));z-index:31;
  width:40px;height:40px;border-radius:50%;border:1px solid rgba(232,184,99,.28);background:rgba(11,7,5,.45);color:var(--gold);
  font-size:16px;cursor:pointer;opacity:.65;display:grid;place-items:center;backdrop-filter:blur(3px);transition:opacity .3s,transform .3s}
.sound:hover{opacity:1;transform:scale(1.06)}
#caption{position:fixed;left:0;right:0;bottom:0;z-index:20;
  padding:0 max(22px,env(safe-area-inset-left,0px)) calc(48px + env(safe-area-inset-bottom,0px));
  display:flex;flex-direction:column;align-items:center;text-align:center;transition:opacity .8s ease}
#lines{max-width:40ch;width:100%}
.ln{font-size:clamp(20px,5.2vw,30px);line-height:1.44;font-weight:500;letter-spacing:.2px;min-height:1.2em;color:var(--bone);
  text-shadow:0 2px 18px rgba(0,0,0,.95),0 0 2px rgba(0,0,0,.9);opacity:0;transform:translateY(8px);filter:blur(4px);margin:.1em 0;
  transition:opacity .6s ease, transform .6s ease, filter .6s ease}
.ln.in{opacity:1;transform:none;filter:none}
.ln.q{font-style:italic;color:var(--gold);font-size:clamp(21px,5.6vw,32px)}
.ln.cursor::after{content:"\0020\2009";border-right:2px solid var(--gold);animation:blink 1s steps(1) infinite;margin-left:1px}
@keyframes blink{50%{border-color:transparent}}
#fork{position:fixed;inset:0;z-index:22;display:none;flex-direction:column;align-items:center;justify-content:flex-end;
  padding:0 16px calc(30px + env(safe-area-inset-bottom,0px));pointer-events:none}
#fork.on{display:flex}
#qtext{position:absolute;top:12%;left:50%;transform:translateX(-50%);width:min(34ch,90%);text-align:center;font-style:italic;
  font-weight:500;font-size:clamp(20px,5.4vw,30px);color:var(--bone);text-shadow:0 2px 20px #000,0 0 3px #000;opacity:0;
  transition:opacity 1.4s ease .2s}
#qtext.in{opacity:1}
#bubbles{display:flex;flex-direction:column;align-items:center;gap:clamp(12px,2.6vh,22px);width:100%;max-width:560px;pointer-events:auto}
.bub{position:relative;width:min(86%,460px);padding:18px 24px;border-radius:40px/44px;cursor:pointer;font-style:italic;
  font-size:clamp(16px,4.3vw,21px);line-height:1.34;text-align:center;color:var(--bone);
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
.b-em{--glow:rgba(255,122,51,.55)} .b-veil{--glow:rgba(150,120,150,.42)} .b-ri{--glow:rgba(121,205,195,.5)}
#end{position:fixed;inset:0;z-index:25;display:none;flex-direction:column;align-items:center;justify-content:center;text-align:center;
  padding:0 26px;gap:.4em;background:radial-gradient(90% 70% at 50% 40%,rgba(11,7,5,.2),rgba(11,7,5,.82))}
#end.on{display:flex;animation:fadein 1.4s ease}
@keyframes fadein{from{opacity:0}to{opacity:1}}
#end h2{font-size:clamp(26px,7vw,40px);font-weight:600;font-style:italic;color:var(--gold);margin:0;text-shadow:0 2px 24px #000}
#end p{max-width:42ch;font-size:clamp(15px,3.6vw,18px);line-height:1.5;color:var(--bone);opacity:.9;margin:.5em 0 0}
#end .sub{color:var(--mute);font-size:clamp(13px,3.2vw,15px);max-width:40ch}
#again{margin-top:1.4em;font-family:"Press Start 2P",monospace;font-size:10px;letter-spacing:1px;color:var(--void);background:var(--gold);
  border:none;border-radius:4px;padding:14px 20px;cursor:pointer;box-shadow:0 6px 24px -6px var(--gold);transition:transform .25s}
#again:hover{transform:translateY(-2px) scale(1.03)}
/* start gate */
#start{position:fixed;inset:0;z-index:40;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:.2em;
  background:radial-gradient(120% 90% at 50% 30%, #241528 0%, #140d0b 55%, #0b0705 100%);cursor:pointer;text-align:center;padding:0 24px}
#start h1{font-family:"Cormorant Garamond",serif;font-weight:600;letter-spacing:4px;font-size:clamp(44px,13vw,86px);margin:0;color:var(--bone);text-shadow:0 2px 30px #000}
#start .sb{font-style:italic;color:var(--gold);opacity:.85;font-size:clamp(15px,4vw,20px);margin-top:-.1em}
#start .go{margin-top:2.2em;font-family:"Press Start 2P",monospace;font-size:10px;letter-spacing:2px;color:var(--mute);animation:pulse 2.2s ease-in-out infinite}
#start.hide{opacity:0;pointer-events:none;transition:opacity 1s ease}
@keyframes pulse{0%,100%{opacity:.3}50%{opacity:.75}}
@media (prefers-reduced-motion:reduce){.art.live{animation:none}.bub.rise{animation:bob 6s ease-in-out infinite}#embers{display:none}.ln.cursor::after{animation:none}#start .go{animation:none}}
</style></head><body>
<div id="stage">
  <div class="art" id="artA"></div>
  <div class="art" id="artB"></div>
  <canvas id="embers"></canvas>
  <div id="grade"></div>
</div>
<div class="brand">KAVASHA</div>
<button class="sound" id="sound" aria-label="sound">&#9834;</button>
<div id="caption"><div id="lines"></div></div>
<div id="fork"><div id="qtext"></div><div id="bubbles"></div></div>
<div id="end">
  <h2>Three thirsts. One name.</h2>
  <p>The same man, the same sand &mdash; and the choice that rose from within decided everything he became.</p>
  <p class="sub">Painted scene, living motion, a composed score and a spoken voice. The full twenty-two paths drop into these same slots.</p>
  <button id="again">&#8634; BEGIN AGAIN</button>
</div>
<div id="start">
  <h1>Kavasha</h1>
  <div class="sb">The thirst that would not die</div>
  <div class="go">&#9654;&ensp;TAP TO BEGIN</div>
</div>

<script>
const IMG = __IMGJSON__, INTRO = __INTRO__, FORK = __FORK__, MUS = __MUS__;
for(const k in IMG){const i=new Image(); i.src=IMG[k];}

let layerTop=document.getElementById("artA"), layerBot=document.getElementById("artB"), curArt=null;
function showArt(key){
  if(key===curArt) return; curArt=key;
  [layerTop,layerBot]=[layerBot,layerTop];
  layerTop.style.backgroundImage=`url(${IMG[key]})`;
  layerTop.classList.remove("live"); void layerTop.offsetWidth; layerTop.classList.add("show","live");
  layerBot.classList.remove("show");
}
const linesEl=document.getElementById("lines");
const reduce=matchMedia("(prefers-reduced-motion:reduce)").matches;
const pause=ms=>new Promise(r=>setTimeout(r,ms));
function clearLines(){linesEl.innerHTML="";}
let skip=false, curVO=null;

/* ---------- narration: typing paced to the spoken clip ---------- */
function typeLine(obj, q){
  const text=obj.t, vo=obj.vo||"";
  return new Promise(res=>{
    const prev=linesEl.querySelector(".cursor"); if(prev) prev.classList.remove("cursor");
    const d=document.createElement("div"); d.className="ln"+(q?" q":"")+" cursor";
    linesEl.appendChild(d); void d.offsetWidth; d.classList.add("in");
    skip=false;
    let perChar=null;
    if(vo){ try{ if(curVO){curVO.pause();} curVO=new Audio(vo); curVO.volume=1.0; MUSIC.duck(true);
      curVO.onended=()=>MUSIC.duck(false);
      curVO.play().then(()=>{ const dur=curVO.duration; if(dur&&isFinite(dur)) perChar=Math.max(24,(dur*1000*0.9)/text.length); }).catch(()=>{MUSIC.duck(false);});
    }catch(e){ MUSIC.duck(false); } }
    if(reduce){ d.textContent=text; return res(); }
    let i=0;
    (function step(){
      if(skip){ d.textContent=text; skip=false; return res(); }
      d.textContent=text.slice(0,++i);
      if(i>=text.length) return res();
      if(perChar){ return setTimeout(step, perChar); }
      const c=text[i-1]; let dl=46;
      if(c===" ") dl=30; if(",;:".includes(c)) dl=300; if("—".includes(c)) dl=260;
      if(".!?”".includes(c)) dl=520;
      setTimeout(step, dl);
    })();
  });
}

let phase="intro", running=false;
async function runIntro(){
  if(running) return; running=true; phase="intro";
  document.getElementById("caption").style.opacity=1;
  for(const b of INTRO){
    showArt(b.art); MUSIC.scene(b.mood); clearLines(); await pause(900);
    for(const ln of b.lines){ await typeLine(ln,false); await pause(900); }
    await pause(500);
  }
  const cur=linesEl.querySelector(".cursor"); if(cur) cur.classList.remove("cursor");
  running=false; enterFork();
}
const forkEl=document.getElementById("fork"), qEl=document.getElementById("qtext"), bubWrap=document.getElementById("bubbles");
function enterFork(){
  phase="fork";
  document.getElementById("caption").style.opacity=0;
  document.getElementById("grade").classList.add("inward");
  showArt(FORK.art); MUSIC.scene(FORK.mood);
  forkEl.classList.add("on");
  qEl.innerHTML=FORK.q; setTimeout(()=>qEl.classList.add("in"),120);
  if(FORK.qvo){ try{ if(curVO)curVO.pause(); curVO=new Audio(FORK.qvo); curVO.volume=1; MUSIC.duck(true); curVO.onended=()=>MUSIC.duck(false); curVO.play().catch(()=>MUSIC.duck(false)); }catch(e){} }
  bubWrap.innerHTML="";
  FORK.choices.forEach((c,idx)=>{
    const b=document.createElement("div"); b.className="bub "+c.cls; b.textContent=c.thought;
    bubWrap.appendChild(b);
    setTimeout(()=>b.classList.add("rise"), 1400 + idx*560);
    b.addEventListener("click",ev=>{ ev.stopPropagation(); choose(idx,b); });
  });
}
async function choose(idx,b){
  if(phase!=="fork") return; phase="pay";
  const c=FORK.choices[idx];
  [...bubWrap.children].forEach(x=>{ if(x!==b){x.classList.remove("rise"); x.classList.add("gone");} });
  b.classList.remove("rise"); b.classList.add("chosen");
  qEl.classList.remove("in");
  await pause(1050);
  forkEl.classList.remove("on");
  document.getElementById("grade").classList.remove("inward");
  showArt(c.art); MUSIC.scene(c.mood);
  const cap=document.getElementById("caption"); cap.style.opacity=1; clearLines();
  await pause(900);
  for(const ln of c.pay){ await typeLine(ln,true); await pause(1100); }
  const cur=linesEl.querySelector(".cursor"); if(cur) cur.classList.remove("cursor");
  await pause(900); MUSIC.scene("river"); showEnd();
}
function showEnd(){ phase="end"; document.getElementById("end").classList.add("on"); }
document.getElementById("again").addEventListener("click",ev=>{ev.stopPropagation(); reset();});
function reset(){ document.getElementById("end").classList.remove("on"); curArt=null; clearLines(); runIntro(); }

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
    toggle(){ on.v=!on.v; if(cur) fade(el[cur], level(cur), 300); return on.v; },
    playing(){ return cur; }
  };
})();
document.getElementById("sound").addEventListener("click",ev=>{ev.stopPropagation();
  const on=MUSIC.toggle(); ev.currentTarget.innerHTML=on?"♪":"✕"; ev.currentTarget.style.opacity=on?"":"1";});

/* ---------- start gate (one tap unlocks audio on phones) ---------- */
const startEl=document.getElementById("start");
function begin(){
  startEl.classList.add("hide"); setTimeout(()=>startEl.remove(),1100);
  MUSIC.init(); MUSIC.scene("lament");
  runIntro();
}
startEl.addEventListener("click",begin,{once:true});
</script></body></html>'''

HTML = (TMPL.replace("__IMGJSON__", json.dumps(imgs))
            .replace("__INTRO__", json.dumps(INTRO))
            .replace("__FORK__", json.dumps(FORK))
            .replace("__MUS__", json.dumps(MUS)))
HTML = HTML.encode("ascii","backslashreplace").decode("ascii")
open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","..","kavasha-reborn.html"),"w",encoding="ascii").write(HTML)
print("bytes:", len(HTML), "(~%.1f MB)"%(len(HTML)/1048576))
