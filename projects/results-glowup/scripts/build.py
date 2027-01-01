"""Write index.html and compositions/*.html for the "average to great" results video.

Times come from assets/words.json (a transcript of the finished cut), so every card,
caption and sound effect lands on the spoken word. Re-run after changing the cut:
    python3 scripts/cut.py ... && (transcribe the cut voice) && python3 scripts/build.py
"""
import json, os, re

E = json.load(open("assets/edit.json"))
DUR = round(E["duration"] + 1.5, 2)  # base.mp4 holds its last frame 1.5 s
RAW = json.load(open("assets/words.json")); RAW = RAW["words"] if isinstance(RAW, dict) else RAW
os.makedirs("compositions", exist_ok=True)

# ---- words: spoken style ("gonna", "gotta") and the few mishearings -----------------------
words = []
for w in RAW:
    words.append({"text": w["word"].strip(), "start": round(w["start"], 3), "end": round(w["end"], 3)})
merged = []
for w in words:
    p = merged[-1] if merged else None
    if p and w["text"].lower().startswith("to") and p["text"].lower() in ("going", "got") and w["start"] - p["end"] < 0.25:
        p["text"] = ("gonna" if p["text"].lower() == "going" else "gotta") + w["text"][2:]
        p["end"] = w["end"]; continue
    merged.append(dict(w))
words = merged
def fix(text, near, new):
    c = [w for w in words if w["text"].lower().strip(".,?!") == text.lower().strip(".,?!") and abs(w["start"] - near) < 0.6]
    if not c: raise SystemExit(f"word not found: {text} @ {near}")
    c[0]["text"] = new
fix("distinctions", 39.0, "distractions.")
fix("up", 3.6, "")
fix("lesson", 3.4, "lesson.")
fix("shop", 170.9, "sharp!")
fix("OK", 15.3, "Okay,")
fix("OK", 77.4, "okay")
fix("OK", 170.4, "Okay,")
words = [w for w in words if w["text"]]

def t_of(text, near):
    """Start of the spoken word `text` nearest `near` (output timeline)."""
    c = [w for w in words if w["text"].lower().strip(".,%?!") == text.lower()]
    if not c: raise SystemExit(f"t_of: {text} not found")
    best = min(c, key=lambda w: abs(w["start"] - near))
    if abs(best["start"] - near) > 1.5: raise SystemExit(f"t_of: {text} near {near} -> {best['start']}")
    return best["start"]

# ---- shared look (the user's glass cards) ----------------------------------------------------
CSS = """
#root{position:absolute;inset:0;font-family:Inter,sans-serif;color:#fff;}
.card{position:absolute;left:84px;width:912px;top:300px;border-radius:36px;padding:30px 36px 32px;
  background:rgba(14,16,24,.78);backdrop-filter:blur(26px) saturate(1.35);-webkit-backdrop-filter:blur(26px) saturate(1.35);
  border:1.5px solid rgba(255,255,255,.22);box-shadow:0 26px 60px rgba(0,0,0,.35),inset 0 1px 0 rgba(255,255,255,.28);}
.eyebrow{display:flex;align-items:center;gap:14px;font:600 28px 'JetBrains Mono',monospace;letter-spacing:.15em;text-transform:uppercase;color:#9CCBFF;}
.eyebrow i{width:11px;height:11px;border-radius:50%;background:#4DA3FF;display:inline-block;box-shadow:0 0 12px #4DA3FF;}
.row{display:flex;align-items:center;gap:22px;margin-top:20px;}
.chip{width:88px;height:88px;border-radius:24px;flex:none;display:flex;align-items:center;justify-content:center;box-shadow:inset 0 1px 0 rgba(255,255,255,.35),0 8px 20px rgba(0,0,0,.25);}
.chip svg{width:50px;height:50px;fill:none;stroke:#fff;stroke-width:2.2;stroke-linecap:round;stroke-linejoin:round;}
.head{font:800 62px/1.06 Inter,sans-serif;letter-spacing:-.025em;}
.sub{font:500 30px/1.2 Inter,sans-serif;color:rgba(255,255,255,.7);margin-top:6px;}
.serif{font-family:'Playfair Display',serif;font-style:italic;font-weight:700;color:#4DA3FF;letter-spacing:-.01em;}
.pill{display:inline-flex;align-items:center;gap:10px;padding:12px 22px;border-radius:999px;font:700 30px Inter,sans-serif;background:rgba(255,255,255,.12);border:1px solid rgba(255,255,255,.2);}
.pill.bad{background:rgba(229,72,77,.92);border-color:rgba(255,255,255,.25);}
.pill.good{background:rgba(36,160,70,.95);}
.pill.blue{background:rgba(24,90,190,.96);}
.tags{display:flex;flex-wrap:wrap;gap:12px;margin-top:18px;}
.stamp{position:absolute;padding:14px 28px;border-radius:14px;font:900 50px Inter,sans-serif;letter-spacing:.02em;text-transform:uppercase;
  background:#E5484D;color:#fff;box-shadow:0 14px 34px rgba(0,0,0,.35);border:3px solid rgba(255,255,255,.9);white-space:nowrap;}
.stamp.navy{background:#1F3A8A;} .stamp.grey{background:#6B7280;} .stamp.gold{background:#C98A00;} .stamp.green{background:#1E9E4A;}
.check{display:flex;align-items:center;gap:16px;font:700 36px Inter,sans-serif;margin-top:10px;}
.badge{width:44px;height:44px;border-radius:50%;display:flex;align-items:center;justify-content:center;flex:none;font:900 30px Inter,sans-serif;}
.badge.g{background:#34C759;} .badge.r{background:#E5484D;}
"""
ICONS = {
    "brain": '<path d="M12 8a5 5 0 0 0-5 5c0 1 .3 2 .8 2.8A5 5 0 0 0 10 24a5 5 0 0 0 6 4.9V8.6A5 5 0 0 0 12 8z" transform="translate(1 -1)"/><path d="M38 8a5 5 0 0 1 5 5c0 1-.3 2-.8 2.8A5 5 0 0 1 40 24a5 5 0 0 1-6 4.9V8.6A5 5 0 0 1 38 8z" transform="translate(-1 -1)"/><path d="M17 36v6M33 36v6M17 28h-3M33 28h3"/>',
    "cap": '<path d="M4 20l21-10 21 10-21 10z"/><path d="M12 24v10c4 4 22 4 26 0V24"/><path d="M46 20v12"/>',
    "ban": '<circle cx="25" cy="25" r="17"/><path d="M13 13l24 24"/>',
    "moon": '<path d="M36 32A15 15 0 0 1 20 10a15 15 0 1 0 16 22z"/>',
    "shield": '<path d="M25 6l16 6v12c0 10-7 17-16 20-9-3-16-10-16-20V12z"/>',
    "list": '<path d="M18 14h22M18 25h22M18 36h22"/><path d="M9 14h2M9 25h2M9 36h2"/>',
    "play": '<path d="M19 15v20l17-10z" fill="#fff"/>',
    "ear": '<path d="M16 20a10 10 0 0 1 20 0c0 7-6 8-6 14a5 5 0 0 1-9 2"/><path d="M21 21a4 4 0 0 1 8 0"/>',
    "two": '<path d="M16 16a9 9 0 0 1 18 2c0 6-14 12-18 20h18"/>',
}
def chip(icon, color):
    return f'<div class="chip" style="background:{color}"><svg viewBox="0 0 50 50">{ICONS[icon]}</svg></div>'

SCENES = []  # (id, start, dur, z)
def add(sid, start, end, body, js, z=20, css=""):
    start = round(start, 3); d = round(end - start, 3)
    L = lambda t: round(t - start, 3)
    html = f"""<template>
  <style>{CSS}{css}</style>
  <div id="root" data-composition-id="{sid}" data-width="1080" data-height="1920" data-layout-allow-overlap>
{body}
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
    const IN = (sel, at, y = 26) => tl.fromTo(sel, {{ opacity: 0, y, scale: 0.96 }}, {{ opacity: 1, y: 0, scale: 1, duration: 0.28, ease: "power3.out" }}, at);
    const POP = (sel, at, r = 0) => tl.fromTo(sel, {{ opacity: 0, scale: 0.4, rotation: r - 8 }}, {{ opacity: 1, scale: 1, rotation: r, duration: 0.32, ease: "back.out(2.4)" }}, at);
    const ROW = (sel, at) => tl.fromTo(sel, {{ opacity: 0, x: -24 }}, {{ opacity: 1, x: 0, duration: 0.26, ease: "power3.out" }}, at);
    const OUT = (sel, at) => tl.to(sel, {{ opacity: 0, y: -18, duration: 0.22, ease: "power2.in" }}, at);
    const GONE = (sel, at) => tl.to(sel, {{ opacity: 0, duration: 0.15 }}, at);
{js(L, d)}
    window.__timelines["{sid}"] = tl;
  </script>
</template>
"""
    open(f"compositions/{sid}.html", "w").write(html)
    SCENES.append((sid, start, d, z))

SFX = []  # (file, time, volume, rate, media-start, duration)
ONSET = {"whoosh": 0.124, "swoosh": 0.303, "pop": 0.117, "impact-bass-1": 0.05, "impact-bass-2": 0.023, "boom": 0.044,
         "ding": 0.186, "glitch": 0.089, "scratch": 0.198, "click-soft": 0.051, "sparkle": 0.025, "riser": 3.982,
         "whoosh-cinematic": 2.502, "crowd": 0.824}
LEN = {"whoosh": 0.57, "swoosh": 0.95, "pop": 0.72, "impact-bass-1": 2.12, "impact-bass-2": 2.59, "boom": 1.22, "ding": 0.79,
       "glitch": 0.86, "scratch": 1.19, "click-soft": 0.37, "sparkle": 1.8, "riser": 10.03, "whoosh-cinematic": 5.54, "crowd": 9.76}
def sfx(f, at, vol, rate=1.0, mstart=0.0, dur=None):
    """Place sound `f` so its hit lands on picture time `at` (one frame late, like a real hit)."""
    # lighter sound design (the user's note: the voice must always win)
    if f in ("swoosh", "sparkle", "crowd", "riser", "whoosh", "whoosh-cinematic"): return
    vol = round(vol * {"pop": 0.35, "boom": 0.25, "impact-bass-1": 0.25, "impact-bass-2": 0.25}.get(f, 0.5), 3)
    start = round(at + 0.033 - (ONSET[f] - mstart) / rate, 3)
    if start < 0: mstart += -start * rate; start = 0.0
    SFX.append((f, start, vol, rate, round(mstart, 3), dur if dur else round((LEN[f] - mstart) / rate, 3)))

# ---- hero words (big type, the ones over a cutout sit behind the head) ---------------------
HERO_CSS = """
.hsmall{position:absolute;left:0;right:0;text-align:center;font:800 64px Inter,sans-serif;letter-spacing:-.01em;-webkit-text-stroke:8px rgba(10,10,14,.75);paint-order:stroke fill;text-shadow:0 6px 24px rgba(0,0,0,.45);}
.hbig{position:absolute;left:0;right:0;text-align:center;font:900 250px/1 Inter,sans-serif;letter-spacing:-.05em;
  background:linear-gradient(180deg,#FFFFFF 0%,#CFE6FF 45%,#4DA3FF 100%);-webkit-background-clip:text;background-clip:text;color:transparent;
  filter:drop-shadow(0 14px 30px rgba(0,0,0,.35));white-space:nowrap;}
.hbig.red{background-image:linear-gradient(180deg,#FFFFFF 0%,#FFD0D2 40%,#FF4D55 100%);}
.hbig.purple{background-image:linear-gradient(180deg,#FFFFFF 0%,#E3D0FF 40%,#9B5CFF 100%);}
.hbig.gold{background-image:linear-gradient(180deg,#FFFFFF 0%,#FFE9A8 40%,#F5B300 100%);}
.hserif{position:absolute;left:0;right:0;text-align:center;font-family:'Playfair Display',serif;font-style:italic;font-weight:800;color:#8CC6FF;-webkit-text-stroke:7px rgba(10,10,14,.8);paint-order:stroke fill;text-shadow:0 6px 24px rgba(0,0,0,.45);}
"""
CUTS = []  # (file, start, dur) cutouts of the speaker over hero words
def hero(sid, start, end, small, small_t, big, big_t, cls="", small_top=300, big_top=380, big_size=250, tail=None, tail_t=None, tail_top=620, cut=None):
    body = f"""
    <div id="{sid}-s" class="hsmall" style="top:{small_top}px">{small}</div>
    <div id="{sid}-b" class="hbig {cls}" style="top:{big_top}px;font-size:{big_size}px">{big}</div>"""
    if tail: body += f'\n    <div id="{sid}-t" class="hserif" style="top:{tail_top}px;font-size:96px">{tail}</div>'
    def js(L, d):
        s = f"""
    tl.fromTo("#{sid}-s", {{opacity:0,y:20}}, {{opacity:1,y:0,duration:.22,ease:"power3.out"}}, {max(0, L(small_t))});
    tl.fromTo("#{sid}-b", {{opacity:0,scale:1.4}}, {{opacity:1,scale:1,duration:.2,ease:"expo.out"}}, {L(big_t)});
    tl.to("#{sid}-b", {{scale:1.05,duration:{round(d - L(big_t) - 0.35, 3)},ease:"none"}}, {round(L(big_t) + 0.2, 3)});"""
        if tail: s += f"""
    tl.fromTo("#{sid}-t", {{opacity:0,y:24}}, {{opacity:1,y:0,duration:.25,ease:"power3.out"}}, {L(tail_t)});"""
        return s + f"""
    tl.to("#root > div", {{opacity:0,duration:.12}}, {round(d - 0.13, 3)});"""
    add(sid, start, end, body, js, z=10, css=HERO_CSS)
    if cut: CUTS.append(cut)

# ==== 0. hook: "This is how you're gonna FAIL your first year." ===========================
T_FAIL = t_of("fail", 0.9)
hero("hook", 0.0, 1.95, "this is how you&rsquo;re gonna", 0.05, "FAIL", T_FAIL, cls="red", big_top=360, big_size=300,
     tail="your first year.", tail_t=t_of("first", 1.3), tail_top=650, cut=("fail", 0.0, 2.0))
sfx("boom", T_FAIL, 0.42); sfx("impact-bass-1", T_FAIL, 0.2)

# ==== 1. welcome to university + congratulations ============================================
T_WEL, T_CON, T_BEL = t_of("Welcome", 4.3), t_of("Congratulations", 5.7), t_of("believe", 8.7)
add("welcome", T_WEL - 0.1, 9.25, f"""
    <div id="wl" class="card">
      <div class="eyebrow"><i></i>First-year survival guide</div>
      <div class="row">{chip('cap', '#2F6BFF')}<div class="head">Welcome to<br><span class="serif">university.</span></div></div>
      <div class="tags"><span id="wl-p1" class="pill good" style="opacity:0">&#x2713; You made it</span><span id="wl-p2" class="pill blue" style="opacity:0">Believe it.</span></div>
    </div>""", lambda L, d: f"""
    IN("#wl", 0); POP("#wl-p1", {L(T_CON)}); POP("#wl-p2", {L(T_BEL)}); OUT("#wl", {round(d - 0.22, 3)});""")
sfx("swoosh", T_WEL - 0.1, 0.28); sfx("sparkle", T_CON, 0.2); sfx("pop", T_BEL, 0.45, 1.1)

# ==== 2. the jersey pun: average (white) -> great (yellow) ===================================
T_HI, T_AVG, T_GREAT = t_of("Hello", 9.4), t_of("average", 11.2), t_of("great", 12.1)
T_SEE, T_PUN, T_FOOT = t_of("see", 13.7), t_of("pun", 16.0), t_of("football", 16.6)
add("pun", T_HI - 0.05, 17.3, f"""
    <div id="nm" class="card" style="width:640px;left:220px;text-align:center;padding:24px 30px">
      <div class="eyebrow" style="justify-content:center"><i></i>Hello there</div>
      <div class="head" style="font-size:58px;margin-top:10px">I&rsquo;m <span class="serif">MJ.</span></div>
    </div>
    <div id="avg" class="stamp grey" style="left:300px;top:560px">AVERAGE.</div>
    <div id="grt" class="stamp gold" style="left:340px;top:560px">GREAT.</div>
    <div id="see" class="pill" style="position:absolute;left:260px;top:560px;background:rgba(16,18,26,.8)">(see what I did there?)</div>
    <div id="pn" class="stamp navy" style="left:240px;top:560px">PUN INTENDED.</div>
    <div id="ft" class="pill bad" style="position:absolute;left:290px;top:680px">&#x2717; Not about football</div>""", lambda L, d: f"""
    IN("#nm", 0); OUT("#nm", {round(L(T_AVG) - 0.25, 3)});
    POP("#avg", {L(T_AVG)}, -5); GONE("#avg", {round(L(T_GREAT) - 0.02, 3)});
    POP("#grt", {L(T_GREAT)}, 4); GONE("#grt", {round(L(T_SEE) - 0.2, 3)});
    POP("#see", {round(L(T_SEE) - 0.1, 3)}); GONE("#see", {round(L(T_PUN) - 0.35, 3)});
    POP("#pn", {round(L(T_PUN) - 0.2, 3)}, -4); POP("#ft", {L(T_FOOT)});
    tl.to(["#pn", "#ft"], {{opacity:0,duration:.15}}, {round(d - 0.16, 3)});""")
sfx("swoosh", T_HI - 0.05, 0.25); sfx("pop", T_AVG, 0.5, 0.85); sfx("ding", T_GREAT, 0.4)
sfx("pop", T_SEE - 0.1, 0.4, 1.15); sfx("pop", T_PUN - 0.2, 0.5); sfx("pop", T_FOOT, 0.45, 1.1)

# ==== 3. the results: full screen, first year -> final year -> the jump ======================
T_M1, T_Y1 = t_of("marks", 17.8), t_of("year", 18.2)
T_M2, T_FIN = t_of("these", 19.0), t_of("final", 20.8)
T_AMZ = t_of("amazing", 22.6)
D_TIMES = [w["start"] for w in words if w["text"].lower().startswith("distinctions") and 23.0 < w["start"] < 25.0]
RES_CSS = """
#bg{position:absolute;inset:0;background:radial-gradient(120% 80% at 50% 30%,#1B2236 0%,#0A0C12 60%,#06070B 100%);}
.rp{position:absolute;left:0;top:0;width:1080px;height:1920px;}
.lab{position:absolute;left:0;right:0;top:300px;text-align:center;font:600 34px 'JetBrains Mono',monospace;letter-spacing:.3em;text-transform:uppercase;color:#9CCBFF;}
.shot{position:absolute;border-radius:26px;box-shadow:0 30px 80px rgba(0,0,0,.55);border:2px solid rgba(255,255,255,.18);background:#fff;}
.stats{position:absolute;left:0;right:0;display:flex;justify-content:center;gap:22px;}
.big{font:900 120px/1 Inter,sans-serif;letter-spacing:-.04em;}
.kpi{display:flex;flex-direction:column;align-items:center;padding:22px 34px;border-radius:28px;background:rgba(255,255,255,.08);border:1.5px solid rgba(255,255,255,.16);}
.kpi b{font:900 86px/1 Inter,sans-serif;letter-spacing:-.04em;} .kpi em{font:600 28px 'JetBrains Mono',monospace;letter-spacing:.12em;text-transform:uppercase;color:rgba(255,255,255,.7);font-style:normal;margin-top:8px;}
.amber{color:#FFB020;} .green{color:#3EE07A;}
.arrow{font:900 110px/1 Inter,sans-serif;color:#fff;}
.dst{position:absolute;padding:14px 28px;border-radius:14px;font:900 44px Inter,sans-serif;letter-spacing:.03em;background:#1E9E4A;border:3px solid #fff;box-shadow:0 14px 34px rgba(0,0,0,.45);}
"""
add("results", T_M1 - 0.5, 25.05, """
    <div id="bg"></div>
    <div id="r1" class="rp">
      <div class="lab">First year</div>
      <img id="r1-img" class="shot" src="assets/results-first-year.jpg" style="left:80px;top:390px;width:920px;height:837px">
      <div id="r1-st" class="stats" style="top:1290px"><div class="kpi"><b class="amber">66%</b><em>average</em></div><div class="kpi"><b>3<span style="font-size:50px;color:rgba(255,255,255,.6)">/10</span></b><em>distinctions</em></div></div>
    </div>
    <div id="r2" class="rp" style="opacity:0">
      <div class="lab" style="color:#8DF0B0">Final year</div>
      <img id="r2-img" class="shot" src="assets/results-final-year.jpg" style="left:270px;top:370px;width:540px;height:1069px">
      <div id="r2-st" class="stats" style="top:1470px"><div class="kpi"><b class="green">84%</b><em>average</em></div><div class="kpi"><b class="green">5<span style="font-size:50px;opacity:.7">/5</span></b><em>distinctions</em></div></div>
    </div>
    <div id="r3" class="rp" style="opacity:0">
      <div class="lab">The glow-up</div>
      <div class="shot" style="left:90px;top:400px;width:430px;height:391px;opacity:.85;background:#fff url(assets/results-first-year.jpg) center/cover"></div>
      <div class="shot" style="left:600px;top:380px;width:330px;height:653px;background:#fff url(assets/results-final-year.jpg) center/cover"></div>
      <div class="stats" style="top:1090px;align-items:center;gap:30px"><span class="big amber">66%</span><span class="arrow">&rarr;</span><span id="r3-n" class="big green">66%</span></div>
      <div class="stats" style="top:1240px"><span id="r3-pl" class="pill good" style="font-size:40px;padding:16px 30px">+18 points &middot; every module a distinction</span></div>
      <div id="d0" class="dst" style="left:110px;top:840px;transform:rotate(-7deg)">DISTINCTION</div>
      <div id="d1" class="dst" style="left:560px;top:1020px;transform:rotate(5deg);opacity:0">DISTINCTION</div>
      <div id="d2" class="dst" style="left:300px;top:1380px;transform:rotate(-3deg);opacity:0">DISTINCTION</div>
    </div>""", lambda L, d: f"""
    tl.fromTo("#bg", {{opacity:0}}, {{opacity:1,duration:.22}}, 0);
    tl.fromTo("#r1", {{opacity:0,y:60}}, {{opacity:1,y:0,duration:.35,ease:"power3.out"}}, 0.05);
    tl.fromTo("#r1-st", {{opacity:0,y:30}}, {{opacity:1,y:0,duration:.3,ease:"back.out(2)"}}, {L(T_Y1)});
    tl.to("#r1", {{x:-1080,duration:.32,ease:"power3.in"}}, {round(L(T_M2) - 0.05, 3)});
    tl.fromTo("#r2", {{opacity:0,x:1080}}, {{opacity:1,x:0,duration:.34,ease:"power3.out"}}, {round(L(T_M2) + 0.2, 3)});
    tl.fromTo("#r2-img", {{scale:1}}, {{scale:1.04,duration:2.4,ease:"none"}}, {round(L(T_M2) + 0.2, 3)});
    tl.fromTo("#r2-st", {{opacity:0,y:30,scale:.8}}, {{opacity:1,y:0,scale:1,duration:.35,ease:"back.out(2.2)"}}, {L(T_FIN)});
    tl.to("#r2", {{opacity:0,scale:.94,duration:.25,ease:"power2.in"}}, {round(L(T_AMZ) - 0.35, 3)});
    tl.fromTo("#r3", {{opacity:0,scale:1.06}}, {{opacity:1,scale:1,duration:.3,ease:"power3.out"}}, {round(L(T_AMZ) - 0.1, 3)});
    tl.fromTo("#r3-n", {{textContent:66}}, {{textContent:84,duration:.9,snap:{{textContent:1}},ease:"power2.out",
      onUpdate:function(){{ const e=document.querySelector("#r3-n"); e.textContent=Math.round(parseFloat(e.textContent))+"%"; }}}}, {round(L(T_AMZ) + 0.1, 3)});
    POP("#r3-pl", {round(L(T_AMZ) + 0.45, 3)});
    tl.set("#d0", {{opacity:0}}, 0);
    """ + "\n".join(f'    POP("#d{i}", {L(t)}, {[-7, 5, -3][i]});' for i, t in enumerate(D_TIMES[:3])) + f"""
    tl.to("#root > div", {{opacity:0,duration:.18}}, {round(d - 0.19, 3)});""", z=45, css=RES_CSS)
sfx("whoosh-cinematic", T_M1 - 0.45, 0.22, 1, 1.9, 1.2)
sfx("pop", T_Y1, 0.45, 0.9)
sfx("swoosh", T_M2 + 0.15, 0.3)
sfx("riser", T_FIN, 0.14, 1, 2.2, 1.9)
sfx("impact-bass-2", T_FIN, 0.26)
sfx("crowd", T_FIN + 0.1, 0.16, 1, 0.75, 3.4)
sfx("pop", T_AMZ + 0.45, 0.4, 1.1)
for i, t in enumerate(D_TIMES[:3]): sfx("ding", t, 0.38, 1 + i * 0.06)
sfx("whoosh", 25.0, 0.26, 1.2)

# ==== 4. first years: listen with an open mind ==============================================
T_IF, T_OPEN, T_TELL = t_of("if", 25.5), t_of("open", 28.8), t_of("tell", 30.4)
add("listen", T_IF - 0.3, 33.85, f"""
    <div id="ls" class="card">
      <div class="eyebrow"><i></i>If you&rsquo;re a first year</div>
      <div class="row">{chip('ear', '#8E5CF7')}<div class="head">Listen with an<br><span class="serif" id="ls-o" style="opacity:0">open mind.</span></div></div>
      <div class="tags"><span id="ls-p" class="pill bad" style="opacity:0">Nobody tells you this</span></div>
    </div>""", lambda L, d: f"""
    IN("#ls", 0); tl.fromTo("#ls-o", {{opacity:0}}, {{opacity:1,duration:.25}}, {L(T_OPEN)});
    POP("#ls-p", {L(T_TELL)}); OUT("#ls", {round(d - 0.22, 3)});""")
sfx("swoosh", T_IF - 0.3, 0.25); sfx("pop", T_TELL, 0.45)

# ==== 5. "I am your Thanos." ==================================================================
T_THA = t_of("Thanos", 34.6)
hero("thanos", 34.0, 36.4, "I am your", t_of("am", 34.2), "THANOS", T_THA, cls="purple", big_top=380, big_size=220, cut=("thanos", 34.0, 2.4))
sfx("boom", T_THA, 0.45); sfx("impact-bass-1", T_THA, 0.18, 0.9)

# ==== the rules ===============================================================================
def rule_hero(sid, n, t_rule, end, cut):
    hero(sid, t_rule - 0.1, end, "rule number", t_rule, f"#{n}", t_of(["one", "two", "three", "four"][n - 1], t_rule + 0.4) if n != 4 else t_rule,
         big_top=370, big_size=290, cut=cut)
    sfx("riser", t_rule, 0.12, 1, 2.6, 1.45)
    sfx("impact-bass-1", t_rule, 0.26)

# ---- rule 1: cut off all distractions
T_R1 = t_of("Rule", 36.6)
rule_hero("rule1", 1, T_R1, 38.0, ("r1", 36.5, 1.5))
T_NEG, T_SPORT, T_ACAD, T_STOP = t_of("negotiations", 40.3), t_of("sport", 41.9), t_of("academic", 49.1), t_of("stop", 50.8)
T_KNOW, T_HARD = t_of("know", 51.8), t_of("difficult", 61.5)
add("r1card", 38.0, 63.25, f"""
    <div id="c1" class="card">
      <div class="eyebrow"><i></i>Rule #1</div>
      <div class="row">{chip('ban', '#E5484D')}<div class="head">Cut off<br><span class="serif">all distractions.</span></div></div>
      <div class="tags"><span id="c1-a" class="pill bad" style="opacity:0">&#x2717; Sport</span><span id="c1-b" class="pill bad" style="opacity:0">&#x2717; Anything not academic</span>
        <span id="c1-p" class="pill" style="opacity:0">&ldquo;But it&rsquo;s good to have a life&rdquo;</span><span id="c1-q" class="pill bad" style="opacity:0">Hard degrees: no life</span></div>
    </div>
    <div id="neg" class="stamp" style="left:140px;top:660px">NO NEGOTIATIONS.</div>
    <div id="stp" class="stamp" style="left:230px;top:660px">IT HAS TO STOP.</div>""", lambda L, d: f"""
    IN("#c1", 0);
    POP("#neg", {L(T_NEG)}, -5); GONE("#neg", {round(L(T_NEG) + 1.3, 3)});
    POP("#c1-a", {L(T_SPORT)}); POP("#c1-b", {L(T_ACAD)});
    POP("#stp", {L(T_STOP)}, 4); GONE("#stp", {round(L(T_STOP) + 1.75, 3)});
    POP("#c1-p", {L(T_KNOW)}); POP("#c1-q", {L(T_HARD)});
    OUT("#c1", {round(d - 0.22, 3)});""")
sfx("swoosh", 38.0, 0.22); sfx("pop", T_NEG, 0.5); sfx("pop", T_SPORT, 0.42, 1.05); sfx("pop", T_ACAD, 0.42, 1.12)
sfx("pop", T_STOP, 0.5, 0.92); sfx("pop", T_KNOW, 0.35, 1.2); sfx("pop", T_HARD, 0.42, 1.0)

# ---- rule 2: don't have a life (the party kind)
T_R2 = t_of("rule", 64.5)
rule_hero("rule2", 2, T_R2, 65.9, ("r2", 64.3, 1.6))
T_CTX, T_PARTY, T_EVERY, T_ANY, T_CAS = t_of("context", 68.1), t_of("partying", 70.0), t_of("every", 72.6), t_of("any", 73.9), t_of("casual", 78.3)
add("r2card", 65.9, 82.75, f"""
    <div id="c2" class="card">
      <div class="eyebrow"><i></i>Rule #2</div>
      <div class="row">{chip('moon', '#7C4DFF')}<div class="head">Don&rsquo;t have a life.<br><span class="serif" id="c2-s" style="opacity:0">(the party kind)</span></div></div>
      <div class="tags"><span id="c2-a" class="pill bad" style="opacity:0">&#x2717; Out every weekend</span><span id="c2-b" class="pill bad" style="opacity:0">&#x2717; Out <u>any</u> weekend</span>
        <span id="c2-c" class="pill good" style="opacity:0">&#x2713; Casual lunch or breakfast</span></div>
    </div>
    <div id="pty" class="stamp" style="left:300px;top:640px">NO PARTYING.</div>""", lambda L, d: f"""
    IN("#c2", 0); tl.fromTo("#c2-s", {{opacity:0}}, {{opacity:1,duration:.25}}, {L(T_CTX)});
    POP("#pty", {L(T_PARTY)}, -4); GONE("#pty", {round(L(T_PARTY) + 1.3, 3)});
    POP("#c2-a", {L(T_EVERY)}); POP("#c2-b", {L(T_ANY)}); POP("#c2-c", {L(T_CAS)});
    OUT("#c2", {round(d - 0.22, 3)});""")
sfx("swoosh", 65.9, 0.22); sfx("pop", T_PARTY, 0.5, 0.9); sfx("pop", T_EVERY, 0.42, 1.05); sfx("pop", T_ANY, 0.42, 1.12); sfx("ding", T_CAS, 0.3)

# ---- rule 3: hobbies that train your brain
T_R3 = t_of("Rule", 82.9)
rule_hero("rule3", 3, T_R3, 84.3, ("r3", 82.8, 1.5))
TAGS = [("Chess", "chess", 92.1), ("Computer science", "computer", 94.3), ("Robotics", "robotics", 95.0),
        ("Societies", "societies", 95.7), ("Reading", "read", 97.1), ("Geopolitics", "geopolitics", 105.3)]
T_SUP, T_MAST = t_of("superpower", 88.0), t_of("master", 109.5)
tag_html = "".join(f'<span id="tg{i}" class="pill blue" style="opacity:0">{n}</span>' for i, (n, _, _) in enumerate(TAGS))
add("r3card", 84.3, 111.6, f"""
    <div id="c3" class="card">
      <div class="eyebrow"><i></i>Rule #3</div>
      <div class="row">{chip('brain', '#2F9BFF')}<div class="head">Hobbies that<br><span class="serif">train your brain.</span></div></div>
      <div style="position:relative"><div class="tags" id="c3-t"><span id="c3-s" class="pill" style="opacity:0;background:rgba(245,179,0,.95);color:#111">Brain = superpower</span>{tag_html}</div>
      <div id="c3-m" class="head" style="position:absolute;left:0;top:24px;font-size:54px;opacity:0">Master the <span class="serif">art of learning.</span></div></div>
    </div>""", lambda L, d: f"""
    IN("#c3", 0); POP("#c3-s", {L(T_SUP)});
    """ + "\n".join(f'    POP("#tg{i}", {L(t_of(k, near))});' for i, (_, k, near) in enumerate(TAGS)) + f"""
    tl.to("#c3-t", {{opacity:0,duration:.18}}, {round(L(T_MAST) - 0.2, 3)});
    tl.fromTo("#c3-m", {{opacity:0,y:16}}, {{opacity:1,y:0,duration:.3,ease:"power3.out"}}, {L(T_MAST)});
    OUT("#c3", {round(d - 0.22, 3)});""")
sfx("swoosh", 84.3, 0.22); sfx("ding", T_SUP, 0.3)
for i, (_, k, near) in enumerate(TAGS): sfx("pop", t_of(k, near), 0.4, 0.95 + i * 0.05)
sfx("sparkle", T_MAST, 0.18)

# ---- YouTube plug
T_YT, T_CHK, T_LONG = t_of("YouTube", 114.0), t_of("check", 115.2), t_of("longer", 116.2)
YT_CSS = """
.btn{position:absolute;right:36px;top:118px;padding:18px 30px;border-radius:999px;font:800 32px Inter,sans-serif;background:#FF0033;}
.btn.done{background:#34C759;}
"""
add("youtube", 111.75, 120.6, f"""
    <div id="yt" class="card" style="height:300px">
      <div class="eyebrow"><i></i>More advice on YouTube</div>
      <div class="row">{chip('play', '#FF0033')}<div><div class="head" style="font-size:56px">Mulanga MJ</div>
        <div class="sub" id="yt-l" style="opacity:0">Long version: <span class="serif">up now</span></div></div></div>
      <div id="yt-b1" class="btn">Subscribe</div><div id="yt-b2" class="btn done" style="opacity:0">&#x2713; Subscribed</div>
    </div>""", lambda L, d: f"""
    IN("#yt", 0);
    tl.to("#yt-b1", {{scale:.9,duration:.08}}, {round(L(T_CHK) - 0.08, 3)}); tl.set("#yt-b1", {{opacity:0}}, {L(T_CHK)});
    tl.fromTo("#yt-b2", {{opacity:0,scale:.9}}, {{opacity:1,scale:1,duration:.25,ease:"back.out(2.5)"}}, {L(T_CHK)});
    tl.to("#yt-l", {{opacity:1,duration:.3}}, {L(T_LONG)});
    OUT("#yt", {round(d - 0.22, 3)});""", css=YT_CSS)
sfx("swoosh", 111.75, 0.25); sfx("click-soft", T_CHK, 0.8)

# ---- rule 4 (the "number four, number three, number three, yes" moment, kept in)
T_FOUR, T_THREE, T_YES = t_of("four", 121.0), t_of("three", 121.7), t_of("Yes", 122.7)
add("rule4", 120.8, 123.0, f"""
    <div id="r4-s" class="hsmall" style="top:300px">rule number</div>
    <div id="r4-b" class="hbig" style="top:370px;font-size:290px">#4</div>
    <div id="r4-c" class="hbig red" style="top:370px;font-size:290px;opacity:0">#3?</div>""", lambda L, d: f"""
    tl.fromTo("#r4-s", {{opacity:0,y:20}}, {{opacity:1,y:0,duration:.22,ease:"power3.out"}}, 0.05);
    tl.fromTo("#r4-b", {{opacity:0,scale:1.4}}, {{opacity:1,scale:1,duration:.2,ease:"expo.out"}}, {L(T_FOUR)});
    tl.to("#r4-b", {{x:-14,duration:.04,repeat:5,yoyo:true}}, {round(L(T_THREE) - 0.02, 3)});
    tl.set("#r4-b", {{opacity:0}}, {round(L(T_THREE) + 0.2, 3)});
    tl.set("#r4-c", {{opacity:1}}, {round(L(T_THREE) + 0.2, 3)});
    tl.fromTo("#r4-c", {{scale:1.15}}, {{scale:1,duration:.2,ease:"expo.out"}}, {round(L(T_THREE) + 0.2, 3)});
    tl.to("#root > div", {{opacity:0,duration:.12}}, {round(d - 0.13, 3)});""", z=10, css=HERO_CSS)
add("r4yes", T_YES - 0.05, 124.15, """
    <div id="r4-y" class="stamp navy" style="left:320px;top:700px">IT&rsquo;S #4, MJ.</div>""", lambda L, d: f"""
    POP("#r4-y", 0.05, -5); tl.to("#r4-y", {{opacity:0,duration:.15}}, {round(d - 0.16, 3)});""", z=21)
CUTS.append(("r4", 120.8, 2.2))
sfx("impact-bass-1", T_FOUR, 0.26); sfx("glitch", T_THREE + 0.2, 0.32, 1, 0.5, 0.36); sfx("pop", T_YES, 0.5, 0.9)
ITEMS = [("Comrades", "comrades", 124.3), ("Rugby &amp; football guys", "rugby", 127.1), ("Cheerleaders", "cheerleaders", 129.1),
         ("Campus politics", "politics", 132.4), ("The daily drama", "drama", 135.5)]
T_KID, T_REAL = t_of("kid", 149.3), t_of("real", 142.7)
item_html = '<div class="tags">' + "".join(f'<span id="c4-{i}" class="pill bad" style="opacity:0">&#x2717; {n}</span>' for i, (n, _, _) in enumerate(ITEMS)) + '</div>'
add("r4card", 123.0, 152.25, f"""
    <div id="c4" class="card">
      <div class="eyebrow"><i></i>Rule #4</div>
      <div class="row">{chip('shield', '#FF9F0A')}<div class="head">Stay away from<br><span class="serif">the noise.</span></div></div>
      {item_html}
    </div>
    <div id="rl" class="stamp navy" style="left:330px;top:660px">FOR REAL.</div>
    <div id="kid" class="stamp" style="left:240px;top:660px">I KID YOU NOT.</div>""", lambda L, d: f"""
    IN("#c4", 0);
    """ + "\n".join(f'    POP("#c4-{i}", {L(t_of(k, near))});' for i, (_, k, near) in enumerate(ITEMS)) + f"""
    POP("#rl", {L(T_REAL)}, -4); GONE("#rl", {round(L(T_REAL) + 1.2, 3)});
    POP("#kid", {L(T_KID)}, 4); GONE("#kid", {round(L(T_KID) + 1.3, 3)});
    OUT("#c4", {round(d - 0.22, 3)});""")
sfx("swoosh", 123.0, 0.22)
for i, (_, k, near) in enumerate(ITEMS): sfx("pop", t_of(k, near), 0.42, 0.95 + i * 0.05)
sfx("pop", T_REAL, 0.45, 0.9); sfx("pop", T_KID, 0.5, 0.9)

# ---- the basics
BASICS = [("Go to classes", "classes", 152.8), ("Attend lectures", "lectures", 153.6), ("Do your tutorials", "tutorials", 154.2), ("Do your homework", "homework", 155.9)]
b_html = "".join(f'<div class="check" id="b{i}" style="opacity:0"><div class="badge g">&#x2713;</div>{n}</div>' for i, (n, _, _) in enumerate(BASICS))
add("basics", 152.25, 157.35, f"""
    <div id="bs" class="card">
      <div class="eyebrow"><i></i>Ignore the noise. Do this:</div>
      {b_html}
    </div>""", lambda L, d: f"""
    IN("#bs", 0);
    """ + "\n".join(f'    ROW("#b{i}", {L(t_of(k, near))});' for i, (_, k, near) in enumerate(BASICS)) + f"""
    OUT("#bs", {round(d - 0.22, 3)});""")
sfx("swoosh", 152.25, 0.22)
for i, (_, k, near) in enumerate(BASICS): sfx("ding", t_of(k, near), 0.28, 1 + i * 0.05)

# ---- golden rules + part 2
T_GOLD = t_of("golden", 158.7)
hero("gold", 157.4, 159.4, "those are the", t_of("those", 157.7), "GOLDEN RULES", T_GOLD, cls="gold", big_top=400, big_size=150, cut=("gold", 157.4, 2.0))
sfx("riser", T_GOLD, 0.13, 1, 2.4, 1.65); sfx("impact-bass-2", T_GOLD, 0.24); sfx("sparkle", T_GOLD + 0.1, 0.2)
T_PART = t_of("part", 161.8)
add("part2", 159.4, 163.3, f"""
    <div id="p2" class="card">
      <div class="eyebrow"><i></i>Coming next</div>
      <div class="row">{chip('two', '#34C759')}<div class="head">Part 2:<br><span class="serif">the obvious things.</span></div></div>
    </div>""", lambda L, d: f"""
    IN("#p2", 0); tl.fromTo("#p2 .row", {{opacity:.35}}, {{opacity:1,duration:.3}}, {L(T_PART)}); OUT("#p2", {round(d - 0.22, 3)});""")
sfx("swoosh", 159.4, 0.22); sfx("pop", T_PART, 0.42)

# ---- follow (and the dancing channel)
END_CSS = """
.fc{position:absolute;left:150px;width:780px;top:330px;border-radius:32px;padding:26px 30px;display:flex;align-items:center;gap:22px;
  background:rgba(16,18,26,.8);backdrop-filter:blur(24px);border:1.5px solid rgba(255,255,255,.22);box-shadow:0 20px 50px rgba(0,0,0,.35);}
.av{width:92px;height:92px;border-radius:50%;background:linear-gradient(135deg,#4DA3FF,#8E5CF7);display:flex;align-items:center;justify-content:center;font:900 38px Inter,sans-serif;flex:none;}
.fb{margin-left:auto;padding:16px 28px;border-radius:999px;font:800 30px Inter,sans-serif;background:#FFC83D;color:#111;}
.fb.done{background:#15803D;color:#fff;position:absolute;right:30px;}
"""
T_FOL, T_DANCE, T_SHARP = t_of("following", 164.6), t_of("dancing", 169.0), t_of("sharp", 170.9)
add("follow", 163.35, 171.5, f"""
    <div id="fc" class="fc"><div class="av">M</div>
      <div><div class="head" style="font-size:40px">@mulanga_mj</div><div class="sub" style="font-size:28px">Uni &amp; career tips</div></div>
      <div id="fb1" class="fb">Follow</div><div id="fb2" class="fb done" style="opacity:0">&#x2713; Following</div></div>
    <div id="dn" class="stamp navy" style="left:120px;top:560px">DANCERS: WRONG CHANNEL.</div>
    <div id="sh" class="stamp gold" style="left:390px;top:700px">SHARP!</div>""", lambda L, d: f"""
    IN("#fc", 0);
    tl.set("#fb1", {{opacity:0}}, {round(L(T_FOL) + 0.3, 3)});
    tl.fromTo("#fb2", {{opacity:0,scale:.9}}, {{opacity:1,scale:1,duration:.25,ease:"back.out(2.5)"}}, {round(L(T_FOL) + 0.3, 3)});
    POP("#dn", {L(T_DANCE)}, -4); GONE("#dn", {round(L(T_SHARP) - 0.1, 3)});
    POP("#sh", {L(T_SHARP)}, 6);
    tl.to("#root > div", {{opacity:0,duration:.1}}, {round(d - 0.11, 3)});""", css=END_CSS)
sfx("swoosh", 163.35, 0.22); sfx("click-soft", T_FOL + 0.3, 0.8); sfx("pop", T_DANCE, 0.45); sfx("pop", T_SHARP, 0.5, 1.1)

# ---- the punchline: "Dear Lord, when do I take off this jersey? I don't like this team."
T_LORD, T_TEAM = t_of("Dear", 171.6), t_of("jersey", 172.8)
sfx("scratch", 171.5, 0.42)
add("jersey", T_LORD - 0.05, DUR, """
    <div id="wj" class="stamp" style="left:250px;top:560px">WRONG JERSEY.</div>""", lambda L, d: f"""
    POP("#wj", {L(T_TEAM)}, -6);""")
sfx("pop", T_TEAM, 0.5, 0.85)

# ---- captions: under the chin, key words in blue -----------------------------------------------
HOLD = [(0.0, 1.95), (T_M1 - 0.5, 25.05), (34.15, 35.5), (T_R1 - 0.05, T_R1 + 0.7), (T_R2 - 0.2, T_R2 + 0.55),
        (T_R3 - 0.05, T_R3 + 0.6), (120.8, 123.0), (157.6, 159.3)]
KEY = {"fail", "first", "university", "congratulations", "average", "great", "pun", "football", "marks", "final", "degree",
       "distinctions", "open", "mind", "save", "thanos", "rule", "distractions", "negotiations", "sport", "academic", "stop",
       "life", "degrees", "difficult", "partying", "weekend", "casual", "lunch", "hobbies", "brain", "superpower", "chess",
       "computer", "science", "robotics", "societies", "books", "geopolitics", "learning", "youtube", "comrades", "rugby",
       "cheerleaders", "politics", "drama", "academics", "real", "ignore", "classes", "lectures", "tutorials", "homework",
       "golden", "rules", "two", "following", "follow", "dancing", "jersey", "team", "four", "three", "one", "sharp"}
cw = [w for w in words if not any(a <= w["start"] < b for a, b in HOLD)]
groups, cur = [], []
for w in cw:
    if cur and (len(cur) == 3 or w["start"] - cur[-1]["end"] >= 0.15 or cur[-1]["text"][-1] in ".,?!"):
        groups.append(cur); cur = []
    cur.append(w)
if cur: groups.append(cur)
FACES = json.load(open("assets/faces.json"))
PIECES = [(s["at"], s["at"] + s["out"] - s["in"]) for s in E["segments"]]
def cap_top(t):
    a, b = next(((x, y) for x, y in PIECES if x <= t < y), PIECES[-1])
    ch = sorted(f[1] for f in FACES if f[1] and a <= f[0] < b)
    if not ch: return 1320
    c = ch[int(len(ch) * 0.85) - 1 if len(ch) > 1 else 0]
    return int(min(max(c + 20, 1270), 1420))
cap_html, cap_js = [], []
for i, gr in enumerate(groups):
    a = max(0.0, gr[0]["start"] - 0.04)
    nxt = groups[i + 1][0]["start"] - 0.04 if i + 1 < len(groups) else DUR
    b = min(max(gr[-1]["end"] + 0.25, a + 0.5), nxt, DUR)
    for h0, h1 in HOLD:
        if a < h0 < b: b = h0
    spans = "".join(f'<span class="{"k" if re.sub(r"[^a-z0-9]+", "", w["text"].lower()) in KEY else ""}">{w["text"]}</span> ' for w in gr)
    cap_html.append(f'    <div id="cg{i}" class="cg" style="top:{cap_top(gr[0]["start"])}px" data-layout-allow-caption-zone>{spans.strip()}</div>')
    cap_js.append(f'    tl.fromTo("#cg{i}", {{opacity:0,scale:.86,y:10}}, {{opacity:1,scale:1,y:0,duration:.12,ease:"back.out(2)"}}, {a:.3f});'
                  f' tl.set("#cg{i}", {{opacity:0}}, {b:.3f});')
CAP_CSS = """
.cg{position:absolute;left:120px;width:760px;top:1300px;text-align:center;font:900 66px/1.08 Inter,sans-serif;letter-spacing:-.02em;color:#fff;
  -webkit-text-stroke:11px rgba(10,10,14,.9);paint-order:stroke fill;text-shadow:0 8px 20px rgba(0,0,0,.35);opacity:0;}
.cg .k{color:#4DA3FF;}
"""
open("compositions/captions.html", "w").write(f"""<template>
  <style>#root{{position:absolute;inset:0;}}{CAP_CSS}</style>
  <div id="root" data-composition-id="captions" data-width="1080" data-height="1920" data-layout-allow-overlap>
{chr(10).join(cap_html)}
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
{chr(10).join(cap_js)}
    window.__timelines["captions"] = tl;
  </script>
</template>
""")

# ---- index.html ------------------------------------------------------------------------------------
hosts = "\n".join(
    f'      <div id="{sid}" data-composition-id="{sid}" data-composition-src="compositions/{sid}.html" data-start="{s}" data-duration="{d}"'
    f' data-track-index="{3 if z == 10 else (8 if z == 45 else 5)}" data-track-kind="graphics" data-width="1080" data-height="1920" style="z-index:{z}"></div>'
    for sid, s, d, z in SCENES)
cut_html = "\n".join(
    f'      <video id="cut-{h}" class="clip" src="assets/cut/{h}.webm" data-start="{s}" data-duration="{d}" data-track-index="4" muted playsinline'
    f' data-layout-allow-occlusion style="position:absolute;left:0;top:0;width:1080px;height:1920px;object-fit:cover;z-index:15"></video>'
    for h, s, d in CUTS)
sfx_html, lanes = [], []
for i, (f, s, vol, rate, ms, dur) in enumerate(sorted(SFX, key=lambda x: x[1])):
    end = s + dur
    lane = next((k for k, e in enumerate(lanes) if e <= s), None)
    if lane is None: lanes.append(end); lane = len(lanes) - 1
    else: lanes[lane] = end
    attrs = (f' data-media-start="{ms}"' if ms else "") + f' data-duration="{dur}"' + (f' data-playback-rate="{rate}"' if rate != 1 else "")
    if f in ("riser", "crowd"): attrs += ' data-fade-out="0.25"'
    sfx_html.append(f'      <audio id="sfx{i}" src="assets/sfx/{f}.mp3" data-start="{s}" data-track-index="{20 + lane}" data-volume="{vol}"{attrs}></audio>')
open("index.html", "w").write(f"""<!doctype html>
<html lang="en" data-resolution="portrait">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1080, height=1920" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <style>
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ margin: 0; width: 1080px; height: 1920px; overflow: hidden; background: #000; }}
      #wm {{ position: absolute; left: 60px; top: 230px; z-index: 40; display: flex; align-items: center; gap: 10px;
        font: 700 26px Inter, sans-serif; color: rgba(255,255,255,.62); text-shadow: 0 2px 8px rgba(0,0,0,.45); }}
      #wm i {{ width: 12px; height: 12px; border-radius: 50%; background: #4DA3FF; display: inline-block; }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{DUR}" data-width="1080" data-height="1920">
      <video id="base" class="clip" src="assets/base.mp4" data-start="0" data-duration="{DUR}" data-track-index="0" muted playsinline
        style="position:absolute;left:0;top:0;width:1080px;height:1920px;object-fit:cover;z-index:1"></video>
{cut_html}
{hosts}
      <div id="captions" data-composition-id="captions" data-composition-src="compositions/captions.html" data-start="0" data-duration="{DUR}"
        data-track-index="6" data-track-kind="captions" data-width="1080" data-height="1920" style="z-index:30"></div>
      <div id="wm" class="clip" data-start="0" data-duration="{DUR}" data-track-index="7" data-layout-ignore><i></i>@mulanga_mj</div>
      <audio id="voice" src="assets/voice.wav" data-start="0" data-duration="{round(E['duration'], 2)}" data-track-index="10" data-volume="1"></audio>
      <audio id="music" src="assets/music.wav" data-start="0" data-duration="{round(DUR - 0.05, 2)}" data-track-index="11" data-volume="1"></audio>
{chr(10).join(sfx_html)}
    </div>
    <script>
      window.__timelines = window.__timelines || {{}};
      window.__timelines["main"] = gsap.timeline({{ paused: true }});
    </script>
  </body>
</html>
""")
print(f"{len(SCENES)} scenes, {len(groups)} caption groups, {len(SFX)} sound effects, {len(CUTS)} cutouts, {DUR}s")
