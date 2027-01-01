"""Write index.html and compositions/*.html for the skincare x forgetting-curve edit.

Times come from assets/edit.json (the cut's word timings), so the cards, captions and
sound effects land on the spoken words. Re-run after changing the cut:
    python3 scripts/cut.py <vocals.wav> && python3 scripts/build.py
"""
import json, os, re

E = json.load(open("assets/edit.json"))
DUR = round(E["duration"] + 1.8, 2)  # base.mp4 holds its last frame 1.8 s for the follow card
W = E["words"]
os.makedirs("compositions", exist_ok=True)

# ---- word fixes (by position, not by text) -------------------------------------------
FIX = {}
def fix(text, start, new):
    for i, w in enumerate(W):
        if w["text"].lower().strip(".,") == text.lower().strip(".,") and abs(w["start"] - start) < 0.05:
            FIX[i] = new
            return
    raise SystemExit(f"word not found: {text} @ {start}")
fix("Learned", 9.50, "Learn")
fix("Derhain.", 10.34, "Dehaene.")
fix("Eden", 16.55, "Ebbing")
fix("House", 16.73, "-haus")
fix("notes.", 40.80, "nose.")
fix("attention", 42.64, "retention")
fix("Sarah", 72.68, "Cera")
fix("V", 72.96, "Ve")
fix("Here", 74.30, "Clear")
fix("6", 68.97, "6")
fix("p", 69.31, "PM.")
fix(".m.", 69.49, "")
fix("exam", 0.86, "exams")
words = []
for i, w in enumerate(W):
    t = FIX.get(i, w["text"])
    if t == "":
        continue
    words.append({"text": t, "start": w["start"], "end": w["end"]})
# join split words back ("Ebbing" + "-haus", "Cera" + "Ve")
merged = []
for w in words:
    if merged and (w["text"].startswith("-") or (merged[-1]["text"] == "Cera" and w["text"] == "Ve")):
        merged[-1]["text"] += w["text"].lstrip("-")
        merged[-1]["end"] = w["end"]
    else:
        merged.append(dict(w))
words = merged

def t_of(text, near):
    """Start time of the spoken word `text` nearest `near` (output timeline)."""
    c = [w for w in words if w["text"].lower().strip(".,%?!") == text.lower()]
    return min(c, key=lambda w: abs(w["start"] - near))["start"]

# ---- shared look -------------------------------------------------------------------------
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
.sub{font:500 30px/1.2 Inter,sans-serif;color:rgba(255,255,255,.68);margin-top:6px;}
.serif{font-family:'Playfair Display',serif;font-style:italic;font-weight:700;color:#4DA3FF;letter-spacing:-.01em;}
.red{color:#FF6B70;}
.pill{display:inline-flex;align-items:center;gap:10px;padding:12px 22px;border-radius:999px;font:700 30px Inter,sans-serif;background:rgba(255,255,255,.12);border:1px solid rgba(255,255,255,.2);}
.pill.bad{background:rgba(229,72,77,.9);border-color:rgba(255,255,255,.25);}
.pill.good{background:rgba(52,199,89,.92);}
.pill.blue{background:rgba(77,163,255,.95);}
.stamp{position:absolute;padding:14px 28px;border-radius:14px;font:900 50px Inter,sans-serif;letter-spacing:.02em;text-transform:uppercase;
  background:#E5484D;color:#fff;box-shadow:0 14px 34px rgba(0,0,0,.35);border:3px solid rgba(255,255,255,.9);}
.stamp.navy{background:#1F3A8A;}
.check{display:flex;align-items:center;gap:18px;font:700 40px Inter,sans-serif;margin-top:16px;}
.badge{width:52px;height:52px;border-radius:50%;display:flex;align-items:center;justify-content:center;flex:none;font:900 30px Inter,sans-serif;}
.badge.g{background:#34C759;} .badge.r{background:#E5484D;}
"""

ICONS = {
    "brain": '<path d="M12 8a5 5 0 0 0-5 5c0 1 .3 2 .8 2.8A5 5 0 0 0 10 24a5 5 0 0 0 6 4.9V8.6A5 5 0 0 0 12 8z" transform="translate(1 -1)"/><path d="M38 8a5 5 0 0 1 5 5c0 1-.3 2-.8 2.8A5 5 0 0 1 40 24a5 5 0 0 1-6 4.9V8.6A5 5 0 0 1 38 8z" transform="translate(-1 -1)"/><path d="M17 36v6M33 36v6M17 28h-3M33 28h3"/>',
    "drop": '<path d="M25 6C19 15 13 21 13 29a12 12 0 0 0 24 0c0-8-6-14-12-23z"/><path d="M19 30a6 6 0 0 0 6 6"/>',
    "book": '<path d="M8 10h13a4 4 0 0 1 4 4v26a3 3 0 0 0-3-3H8z"/><path d="M42 10H29a4 4 0 0 0-4 4v26a3 3 0 0 1 3-3h14z"/>',
    "chart": '<path d="M8 8v34h34"/><path d="M12 14c6 14 12 18 28 20"/>',
    "repeat": '<path d="M10 20a14 14 0 0 1 26-6l3 4"/><path d="M39 8v10H29"/><path d="M40 30a14 14 0 0 1-26 6l-3-4"/><path d="M11 42V32h10"/>',
    "phone": '<path d="M14 7h8l3 9-5 3a24 24 0 0 0 11 11l3-5 9 3v8a4 4 0 0 1-4 4C21 40 10 29 10 11a4 4 0 0 1 4-4z"/>',
    "play": '<path d="M19 15v20l17-10z" fill="#fff"/>',
    "heart": '<path d="M25 41S9 31 9 19a8 8 0 0 1 16-3 8 8 0 0 1 16 3c0 12-16 22-16 22z"/>',
    "spark": '<path d="M25 7l4 12 12 4-12 4-4 12-4-12-12-4 12-4z"/>',
}
def chip(icon, color):
    return f'<div class="chip" style="background:{color}"><svg viewBox="0 0 50 50">{ICONS[icon]}</svg></div>'

def scene(sid, dur, body, js, extra_css=""):
    html = f"""<template>
  <style>{CSS}{extra_css}</style>
  <div id="root" data-composition-id="{sid}" data-width="1080" data-height="1920" data-layout-allow-overlap>
{body}
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
    const IN = (sel, at, y = 26) => tl.fromTo(sel, {{ opacity: 0, y, scale: 0.96 }}, {{ opacity: 1, y: 0, scale: 1, duration: 0.28, ease: "power3.out" }}, at);
    const POP = (sel, at, r = 0) => tl.fromTo(sel, {{ opacity: 0, scale: 0.4, rotation: r - 8 }}, {{ opacity: 1, scale: 1, rotation: r, duration: 0.32, ease: "back.out(2.4)" }}, at);
    const OUT = (sel, at) => tl.to(sel, {{ opacity: 0, y: -18, duration: 0.22, ease: "power2.in" }}, at);
{js}
    window.__timelines["{sid}"] = tl;
  </script>
</template>
"""
    open(f"compositions/{sid}.html", "w").write(html)
    return sid

SCENES = []  # (id, start, dur, z)
def add(sid, start, end, body, js, z=20, css=""):
    start = round(start, 3); d = round(end - start, 3)
    L = lambda t: round(t - start, 3)
    scene(sid, d, body, js(L, d), css)
    SCENES.append((sid, start, d, z))

# ---- 1. hook ---------------------------------------------------------------------------------
add("hook", 0.12, 4.40, f"""
    <div id="hook-card" class="card">
      <div class="eyebrow"><i></i>Why you forget everything</div>
      <div class="row">{chip('brain', '#8E5CF7')}
        <div><div class="head" id="hook-l1">Cram tonight.</div><div class="head serif" id="hook-l2">Blank tomorrow.</div></div></div>
      <div class="row" style="gap:16px;margin-top:24px"><span class="pill bad" id="hook-p1">&#x2717; Not dumb</span><span class="pill bad" id="hook-p2">&#x2717; Not stupid</span></div>
    </div>""", lambda L, d: f"""
    IN("#hook-card", 0);
    tl.fromTo("#hook-l1", {{opacity:0,x:-20}}, {{opacity:1,x:0,duration:.25,ease:"power3.out"}}, {L(t_of('cram',0.36))});
    tl.fromTo("#hook-l2", {{opacity:0,x:-20}}, {{opacity:1,x:0,duration:.25,ease:"power3.out"}}, {L(t_of('remember',2.04))});
    POP("#hook-p1", {L(t_of('dumb',3.0))}); POP("#hook-p2", {L(t_of('stupid',3.38))});
    OUT("#hook-card", {round(d-0.24,3)});""")

# ---- hero words (kinetic type, some behind the speaker) ------------------------------------
HERO_CSS = """
.hsmall{position:absolute;left:0;right:0;text-align:center;font:700 64px Inter,sans-serif;letter-spacing:-.01em;-webkit-text-stroke:8px rgba(10,10,14,.75);paint-order:stroke fill;text-shadow:0 6px 24px rgba(0,0,0,.45);}
.hbig{position:absolute;left:0;right:0;text-align:center;font:900 250px/1 Inter,sans-serif;letter-spacing:-.05em;
  background:linear-gradient(180deg,#FFFFFF 0%,#CFE6FF 45%,#4DA3FF 100%);-webkit-background-clip:text;background-clip:text;color:transparent;
  filter:drop-shadow(0 14px 30px rgba(0,0,0,.35));}
.hserif{position:absolute;left:0;right:0;text-align:center;font-family:'Playfair Display',serif;font-style:italic;font-weight:800;color:#6FB6FF;-webkit-text-stroke:7px rgba(10,10,14,.8);paint-order:stroke fill;text-shadow:0 6px 24px rgba(0,0,0,.45);}
"""
def hero(sid, start, end, small, big, big_t, small_top, big_top, big_size=250, small_cls="hsmall", small_size=64):
    add(sid, start, end, f"""
    <div id="{sid}-s" class="{small_cls}" style="top:{small_top}px;font-size:{small_size}px">{small}</div>
    <div id="{sid}-b" class="hbig" style="top:{big_top}px;font-size:{big_size}px">{big}</div>""", lambda L, d: f"""
    tl.fromTo("#{sid}-s", {{opacity:0,y:20}}, {{opacity:1,y:0,duration:.22,ease:"power3.out"}}, 0);
    tl.fromTo("#{sid}-b", {{opacity:0,scale:1.35}}, {{opacity:1,scale:1,duration:.2,ease:"expo.out"}}, {L(big_t)});
    tl.to("#{sid}-b", {{scale:1.04,duration:{round(d - L(big_t) - 0.2, 3)},ease:"none"}}, {round(L(big_t)+0.2,3)});
    tl.to(["#{sid}-s","#{sid}-b"], {{opacity:0,duration:.12}}, {round(d-0.13,3)});""", z=10, css=HERO_CSS)

T_CURVE = t_of("forgetting", 4.62)
hero("hero1", 4.40, 5.48, "the forgetting", "CURVE", t_of("forgetting", 4.62), 560, 680)

# ---- 2. wash my face ------------------------------------------------------------------------
add("wash", 5.62, 7.70, f"""
    <div id="wash-card" class="card">
      <div class="eyebrow"><i></i>Skincare &times; study science</div>
      <div class="row">{chip('drop', '#2F9BFF')}<div class="head">Wash face.<br><span class="serif">Learn why you forget.</span></div></div>
    </div>""", lambda L, d: f"""
    IN("#wash-card", 0); OUT("#wash-card", {round(d-0.24,3)});""")

# ---- 3. the book ---------------------------------------------------------------------------
add("book", 7.86, 10.80, f"""
    <div id="book-card" class="card">
      <div class="eyebrow"><i></i>Read it 3 years ago</div>
      <div class="row">{chip('book', '#FF9F0A')}
        <div><div class="head">How We <span class="serif">Learn</span></div><div class="sub" id="book-a">Stanislas Dehaene &middot; neuroscientist</div></div></div>
    </div>""", lambda L, d: f"""
    IN("#book-card", 0);
    tl.fromTo("#book-a", {{opacity:0}}, {{opacity:1,duration:.3}}, {L(t_of('book',9.00))});
    OUT("#book-card", {round(d-0.24,3)});""")

# ---- 4. products (flat lay, leader lines) -------------------------------------------------
PROD_CSS = """
.plabel{position:absolute;padding:12px 20px;border-radius:18px;background:rgba(16,18,26,.72);backdrop-filter:blur(18px);border:1.5px solid rgba(255,255,255,.25);
  font:700 30px/1.15 Inter,sans-serif;text-align:center;}
.plabel span{display:block;font:600 28px 'JetBrains Mono',monospace;letter-spacing:.14em;text-transform:uppercase;color:#9CCBFF;margin-bottom:4px;}
.pline{position:absolute;width:3px;background:linear-gradient(#fff,rgba(255,255,255,.2));transform-origin:top center;}
.pdot{position:absolute;width:18px;height:18px;border-radius:50%;background:#fff;box-shadow:0 0 0 6px rgba(255,255,255,.3);}
.ptitle{position:absolute;left:0;right:0;top:300px;text-align:center;font:800 58px Inter,sans-serif;text-shadow:0 6px 20px rgba(0,0,0,.35);}
"""
PRODS = [  # label x-centre, label top, line x, line top, line bottom
    ("Step 1", "Blemish<br>Control Cleanser", 280, 440, 362, 570, 650),
    ("Step 2", "Blemish<br>Control Gel", 560, 580, 640, 700, 800),
    ("Step 3", "Oil Control<br>Gel-Cream", 730, 380, 860, 500, 830),
]
pb, pj = [], []
for i, (k, name, lx, ly, x, y0, y1) in enumerate(PRODS):
    pb.append(f'<div id="p{i}-l" class="plabel" style="left:{lx-140}px;width:280px;top:{ly}px"><span>{k}</span>{name}</div>'
              f'<div id="p{i}-ln" class="pline" style="left:{x-1}px;top:{y0}px;height:{y1-y0}px"></div>'
              f'<div id="p{i}-d" class="pdot" style="left:{x-9}px;top:{y1-9}px"></div>')
add("products", 10.90, 13.68, f"""
    <div id="prod-t" class="ptitle">My routine <span class="serif">right now</span></div>
    {''.join(pb)}""", lambda L, d: f"""
    tl.fromTo("#prod-t", {{opacity:0,y:20}}, {{opacity:1,y:0,duration:.25,ease:"power3.out"}}, 0.05);
    """ + "\n".join(f"""
    tl.fromTo("#p{i}-d", {{opacity:0,scale:0}}, {{opacity:1,scale:1,duration:.2,ease:"back.out(3)"}}, {round(0.3+i*0.32,3)});
    tl.fromTo("#p{i}-ln", {{opacity:0,scaleY:0}}, {{opacity:1,scaleY:1,duration:.22,ease:"power2.out"}}, {round(0.3+i*0.32,3)});
    POP("#p{i}-l", {round(0.38+i*0.32,3)});""" for i in range(3)) + f"""
    tl.to("#root > *", {{opacity:0,duration:.2}}, {round(d-0.22,3)});""", css=PROD_CSS)

# ---- 5/12. the forgetting curve chart ------------------------------------------------------
CURVE_CSS = """
.cv{position:absolute;left:84px;width:912px;top:296px;height:400px;}
.stat{position:absolute;right:36px;top:22px;text-align:right;}
.stat b{display:block;font:900 92px/1 Inter,sans-serif;color:#4DA3FF;letter-spacing:-.04em;}
.stat em{font:600 28px 'JetBrains Mono',monospace;letter-spacing:.12em;text-transform:uppercase;color:rgba(255,255,255,.7);font-style:normal;}
.axis{stroke:rgba(255,255,255,.35);stroke-width:2;fill:none;}
.cp{stroke:#4DA3FF;stroke-width:7;fill:none;stroke-linecap:round;filter:drop-shadow(0 0 10px rgba(77,163,255,.7));}
.pt{fill:#fff;stroke:#4DA3FF;stroke-width:5;}
.tk{font:600 32px 'JetBrains Mono',monospace;fill:rgba(255,255,255,.75);letter-spacing:.06em;}
.pv{font:800 36px Inter,sans-serif;fill:#fff;}
.who{position:absolute;left:36px;top:84px;}
"""
# chart space: x 0..760 (now, 1 hr, 1 day, 1 week), y 0..220 (100% .. 0%)
PTS = {"now": (0, 100), "1 HR": (190, 50), "1 DAY": (470, 30), "1 WEEK": (740, 20)}
def Y(p): return round(220 - p * 2.2, 1)
P1 = f"M0,{Y(100)} C60,{Y(80)} 120,{Y(52)} 190,{Y(50)}"
P2 = f"M190,{Y(50)} C290,{Y(44)} 380,{Y(31)} 470,{Y(30)}"
P3 = f"M470,{Y(30)} C570,{Y(27)} 660,{Y(21)} 740,{Y(20)}"
def curve_svg(pre, drawn):
    dots = "".join(f'<circle id="{pre}-c{i}" class="pt" cx="{x}" cy="{Y(p)}" r="11"/>'
                   f'<text class="tk" x="{x}" y="262" text-anchor="{"start" if i==0 else "middle"}">{k}</text>'
                   + (f'<text id="{pre}-v{i}" class="pv" x="{x+14 if i else x+18}" y="{Y(p)-20}">{p}%</text>' if i else "")
                   for i, (k, (x, p)) in enumerate(PTS.items()))
    return f"""<svg viewBox="-20 -20 800 300" style="position:absolute;left:46px;top:116px;width:820px;height:270px;overflow:visible">
        <path class="axis" d="M0,0 V220 H760"/>
        <path id="{pre}-p1" class="cp" d="{P1}" pathLength="1" stroke-dasharray="1" stroke-dashoffset="{0 if 'p1' in drawn else 1}"/>
        <path id="{pre}-p2" class="cp" d="{P2}" pathLength="1" stroke-dasharray="1" stroke-dashoffset="1"/>
        <path id="{pre}-p3" class="cp" d="{P3}" pathLength="1" stroke-dasharray="1" stroke-dashoffset="1"/>
        {dots}</svg>"""

t_hour, t_half = t_of("hour", 19.77), t_of("half", 21.37)
add("curve1", 13.80, 22.44, f"""
    <style>#c1-c2,#c1-c3,#c1-v2,#c1-v3{{opacity:0}}</style>
    <div id="c1" class="card cv">
      <div class="eyebrow"><i></i>The forgetting curve</div>
      <div id="c1-who" class="sub who">Hermann Ebbinghaus, 1885</div>
      <div id="c1-stat" class="stat"><b id="c1-n">100%</b><em>still remembered</em></div>
      {curve_svg('c1', [])}
    </div>""", lambda L, d: f"""
    IN("#c1", 0);
    POP("#c1-c0", 0.3);
    tl.to("#c1-p1", {{strokeDashoffset:0.35,duration:{round(L(t_of('quickly',14.57))-0.3,3)},ease:"power1.inOut"}}, 0.3);
    tl.fromTo("#c1-who", {{opacity:0,x:-14}}, {{opacity:1,x:0,duration:.3}}, {L(t_of('Ebbinghaus',16.55))});
    tl.to("#c1-p1", {{strokeDashoffset:0,duration:.5,ease:"power2.out"}}, {L(t_hour)});
    POP("#c1-c1", {round(L(t_hour)+0.45,3)});
    tl.fromTo("#c1-n", {{textContent:100}}, {{textContent:50,duration:.5,snap:{{textContent:1}},ease:"power2.out",
      onUpdate:function(){{ const e=document.querySelector("#c1-n"); e.textContent=Math.round(parseFloat(e.textContent))+"%"; }}}}, {L(t_half)});
    POP("#c1-v1", {L(t_half)});
    OUT("#c1", {round(d-0.24,3)});""", css=CURVE_CSS)

t30, t20, t_tel = t_of("30", 44.04), t_of("20", 48.06), t_of("broken", 50.44)
add("curve2", 41.16, 51.84, f"""
    <div id="c2" class="card cv">
      <div class="eyebrow"><i></i>The forgetting curve</div>
      <div id="c2-stat" class="stat"><b id="c2-n">50%</b><em id="c2-lab">after 1 hour</em></div>
      {curve_svg('c2', ['p1'])}
    </div>
    <div id="tel" class="card" style="opacity:0">
      <div class="eyebrow"><i></i>Same thing, every time</div>
      <div class="row">{chip('phone', '#34C759')}<div class="head">That&rsquo;s why<br><span class="serif">broken telephone</span> exists.</div></div>
    </div>""", lambda L, d: f"""
    IN("#c2", 0);
    tl.to("#c2-p2", {{strokeDashoffset:0,duration:.55,ease:"power2.out"}}, {round(L(t_of('first',41.94)),3)});
    POP("#c2-c2", {round(L(t30)-0.05,3)}); POP("#c2-v2", {L(t30)});
    tl.set("#c2-n", {{textContent:"30%"}}, {L(t30)}); tl.set("#c2-lab", {{textContent:"after 1 day"}}, {L(t30)});
    tl.fromTo("#c2-n", {{scale:1.3}}, {{scale:1,duration:.3,ease:"back.out(2)"}}, {L(t30)});
    tl.to("#c2-p3", {{strokeDashoffset:0,duration:.6,ease:"power2.out"}}, {round(L(t_of('week',46.58)),3)});
    POP("#c2-c3", {round(L(t20)-0.05,3)}); POP("#c2-v3", {L(t20)});
    tl.set("#c2-n", {{textContent:"20%"}}, {L(t20)}); tl.set("#c2-lab", {{textContent:"after 1 week"}}, {L(t20)});
    tl.fromTo("#c2-n", {{scale:1.3}}, {{scale:1,duration:.3,ease:"back.out(2)"}}, {L(t20)});
    tl.to("#c2", {{opacity:0,y:-18,duration:.22,ease:"power2.in"}}, {round(L(t_of('This',49.68))-0.1,3)});
    IN("#tel", {round(L(t_of('This',49.68))+0.08,3)});
    OUT("#tel", {round(d-0.24,3)});""", css=CURVE_CSS)

# ---- 6. the fix + hero 2 ---------------------------------------------------------------------
add("fix", 24.48, 28.36, f"""
    <div id="fix-card" class="card">
      <div class="eyebrow"><i></i>The fix</div>
      <div class="row">{chip('repeat', '#34C759')}<div class="head">There&rsquo;s a way to<br><span class="serif">beat the curve.</span></div></div>
    </div>""", lambda L, d: f"""
    IN("#fix-card", 0); OUT("#fix-card", {round(d-0.2,3)});""")
T_SPACED = t_of("spaced", 28.48)
add("hero2", 28.40, 29.64, f"""
    <div id="h2-b" class="hbig" style="top:300px;font-size:210px">SPACED</div>
    <div id="h2-s" class="hserif" style="top:520px;font-size:120px">repetition</div>""", lambda L, d: f"""
    tl.fromTo("#h2-b", {{opacity:0,scale:1.4}}, {{opacity:1,scale:1,duration:.2,ease:"expo.out"}}, {L(T_SPACED)});
    tl.fromTo("#h2-s", {{opacity:0,y:24}}, {{opacity:1,y:0,duration:.25,ease:"power3.out"}}, {L(t_of('repetition',28.86))});
    tl.to(["#h2-b","#h2-s"], {{opacity:0,duration:.12}}, {round(d-0.13,3)});""", z=20, css=HERO_CSS)

# ---- 7. moisturizer + stamps ------------------------------------------------------------------
add("tube", 29.74, 33.02, f"""
    <div id="tube-l" class="plabel" style="left:560px;top:420px;width:420px"><span>Step 3</span>Oil Control<br>Moisturising Gel-Cream</div>
    <div id="tube-ln" class="pline" style="left:640px;top:560px;height:190px"></div>
    <div id="tube-d" class="pdot" style="left:631px;top:741px"></div>""", lambda L, d: f"""
    tl.fromTo("#tube-d", {{opacity:0,scale:0}}, {{opacity:1,scale:1,duration:.2,ease:"back.out(3)"}}, 0.15);
    tl.fromTo("#tube-ln", {{opacity:0,scaleY:0}}, {{opacity:1,scaleY:1,duration:.2}}, 0.15);
    POP("#tube-l", 0.25);
    tl.to("#root > *", {{opacity:0,duration:.2}}, {round(d-0.22,3)});""", css=PROD_CSS)
add("letsgo", round(t_of("Let's", 34.08) - 0.03, 3), 35.40, """
    <div id="lg" class="stamp navy" style="left:300px;top:420px">LET&rsquo;S GO.</div>""", lambda L, d: f"""
    POP("#lg", 0.03, -6); tl.to("#lg", {{opacity:0,duration:.15}}, {round(d-0.16,3)});""")
add("manly", round(t_of("manly", 36.58) - 0.05, 3), 41.0, f"""
    <div id="mn" class="stamp" style="left:250px;top:400px">THE MANLY WAY.</div>
    <div id="oil" class="pill" style="position:absolute;left:330px;top:540px;background:rgba(16,18,26,.72)">Oil zone: my nose</div>""", lambda L, d: f"""
    POP("#mn", 0.05, -5);
    tl.to("#mn", {{opacity:0,duration:.15}}, {round(L(t_of('My',39.32))-0.2,3)});
    POP("#oil", {L(t_of('oil',39.48))});
    tl.to("#oil", {{opacity:0,duration:.15}}, {round(d-0.16,3)});""")

# ---- 13. learn smart, copying notes -> hero 3 -------------------------------------------------
t_smart, t_copy, t_doesnt = t_of("smart", 55.58), t_of("copying", 58.24), t_of("doesn't", 60.08)
add("smart", 52.58, 61.44, f"""
    <div id="sm-card" class="card">
      <div class="eyebrow"><i></i>How top students study</div>
      <div class="head" style="margin-top:14px">Learn <span class="serif">smart,</span> not hard.</div>
      <div class="check" id="sm-r1" style="opacity:0"><div class="badge r" id="sm-x">&#x2717;</div>Copying notes again &amp; again</div>
    </div>""", lambda L, d: f"""
    IN("#sm-card", 0);
    tl.fromTo("#sm-r1", {{opacity:0,x:-20}}, {{opacity:1,x:0,duration:.25,ease:"power3.out"}}, {L(t_copy)});
    tl.fromTo("#sm-x", {{scale:0}}, {{scale:1,duration:.3,ease:"back.out(3)"}}, {L(t_doesnt)});
    OUT("#sm-card", {round(d-0.22,3)});""")
T_ACTIVE = t_of("active", 62.24)
add("hero3", 61.50, 63.32, f"""
    <div id="h3-s" class="hserif" style="top:320px;font-size:110px">active</div>
    <div id="h3-b" class="hbig" style="top:430px;font-size:240px">RECALL</div>""", lambda L, d: f"""
    tl.fromTo("#h3-s", {{opacity:0,y:20}}, {{opacity:1,y:0,duration:.22,ease:"power3.out"}}, {round(L(t_of('called',61.86)),3)});
    tl.fromTo("#h3-b", {{opacity:0,scale:1.35}}, {{opacity:1,scale:1,duration:.2,ease:"expo.out"}}, {round(L(T_ACTIVE),3)});
    tl.to(["#h3-s","#h3-b"], {{opacity:0,duration:.12}}, {round(d-0.13,3)});""", z=10, css=HERO_CSS)

# ---- 15/16. YouTube + thank you (these also cover the old burned-in "YT:" text) -------------
YT_CSS = """
.yt{top:300px;height:300px;background:rgba(16,18,26,.9);}
.btn{position:absolute;right:36px;top:118px;padding:18px 30px;border-radius:999px;font:800 32px Inter,sans-serif;background:#FF0033;}
.btn.done{background:#34C759;}
"""
add("youtube", 63.34, 71.50, f"""
    <div id="yt" class="card yt">
      <div class="eyebrow"><i></i>Full breakdown on YouTube</div>
      <div class="row">{chip('play', '#FF0033')}<div><div class="head" style="font-size:56px">Mulanga MJ</div>
        <div class="sub" id="yt-when">New video &middot; <span class="serif">today, 6 PM</span></div></div></div>
      <div id="yt-b1" class="btn">Subscribe</div><div id="yt-b2" class="btn done" style="opacity:0">&#x2713; Subscribed</div>
    </div>""", lambda L, d: f"""
    tl.fromTo("#yt", {{opacity:0,scale:.96}}, {{opacity:1,scale:1,duration:.25,ease:"power3.out"}}, 0);
    tl.fromTo("#yt-when", {{opacity:0}}, {{opacity:1,duration:.3}}, {L(t_of('today',67.89))});
    tl.to("#yt-b1", {{scale:.9,duration:.08}}, {round(L(t_of('channel',70.95))-0.08,3)});
    tl.set("#yt-b1", {{opacity:0}}, {L(t_of('channel',70.95))});
    tl.fromTo("#yt-b2", {{opacity:0,scale:.9}}, {{opacity:1,scale:1,duration:.25,ease:"back.out(2.5)"}}, {L(t_of('channel',70.95))});""", css=YT_CSS)
add("thanks", 71.50, 74.24, f"""
    <div id="th" class="card yt">
      <div class="eyebrow"><i></i>Taking care of me</div>
      <div class="row">{chip('heart', '#2F9BFF')}<div class="head">Thank you,<br><span class="serif">CeraVe.</span></div></div>
    </div>""", lambda L, d: f"""
    tl.fromTo("#th", {{opacity:1}}, {{opacity:1,duration:.01}}, 0);
    tl.fromTo("#th .row", {{opacity:0,y:16}}, {{opacity:1,y:0,duration:.25,ease:"power3.out"}}, 0.02);
    tl.to("#th", {{opacity:0,duration:.18}}, {round(d-0.19,3)});""", css=YT_CSS)

# ---- 17. end: results + follow card -----------------------------------------------------------
END_CSS = """
.fc{position:absolute;left:150px;width:780px;top:820px;border-radius:32px;padding:26px 30px;display:flex;align-items:center;gap:22px;
  background:rgba(16,18,26,.72);backdrop-filter:blur(24px);border:1.5px solid rgba(255,255,255,.22);box-shadow:0 20px 50px rgba(0,0,0,.35);}
.av{width:92px;height:92px;border-radius:50%;background:linear-gradient(135deg,#4DA3FF,#8E5CF7);display:flex;align-items:center;justify-content:center;font:900 38px Inter,sans-serif;flex:none;}
.fb{margin-left:auto;padding:16px 28px;border-radius:999px;font:800 30px Inter,sans-serif;background:#FFC83D;color:#111;}
.fb.done{background:#34C759;color:#fff;position:absolute;right:30px;}
"""
t_clear, t_ctrl, t_nothing = t_of("Clear", 74.30), t_of("controlled", 76.42), t_of("nothing", 78.18)
add("end", 74.30, DUR, f"""
    <div id="res" class="card">
      <div class="eyebrow"><i></i>The result</div>
      <div class="check" id="e1" style="opacity:0"><div class="badge g">&#x2713;</div>Clear-looking skin</div>
      <div class="check" id="e2" style="opacity:0"><div class="badge g">&#x2713;</div>Oil under control</div>
    </div>
    <div id="fc" class="fc" style="opacity:0"><div class="av">M</div>
      <div><div class="head" style="font-size:40px">@mulanga_mj</div><div class="sub" style="font-size:28px">Study hacks &middot; every day</div></div>
      <div id="fb1" class="fb">Follow</div><div id="fb2" class="fb done" style="opacity:0">&#x2713; Following</div></div>""", lambda L, d: f"""
    IN("#res", 0);
    tl.fromTo("#e1", {{opacity:0,x:-20}}, {{opacity:1,x:0,duration:.25,ease:"power3.out"}}, {L(t_clear)+0.3});
    tl.fromTo("#e2", {{opacity:0,x:-20}}, {{opacity:1,x:0,duration:.25,ease:"power3.out"}}, {L(t_ctrl)});
    IN("#fc", {round(L(t_nothing)-0.5,3)});
    tl.set("#fb1", {{opacity:0}}, {round(L(t_nothing)+0.55,3)});
    tl.fromTo("#fb2", {{opacity:0,scale:.9}}, {{opacity:1,scale:1,duration:.25,ease:"back.out(2.5)"}}, {round(L(t_nothing)+0.55,3)});""", css=END_CSS)

# ---- captions ------------------------------------------------------------------------------------
HOLD = [(4.40, 5.50), (28.36, 29.70), (61.90, 63.36)]  # hero-word windows: no captions
KEY = {"cram", "remember", "anything", "dumb", "stupid", "forgetting", "curve", "face", "book", "learn", "dehaene", "products",
       "quickly", "lose", "ebbinghaus", "paper", "hour", "half", "counteract", "spaced", "repetition", "oil", "moisturizer",
       "manly", "man", "nose", "first", "day", "retention", "30%", "week", "20%", "broken", "telephone", "smart", "hard", "copying",
       "notes", "doesn't", "active", "recall", "youtube", "today", "6", "pm", "cerave", "clear", "skin", "controlled", "nothing", "go"}
cw = [w for w in words if not any(a <= w["start"] < b for a, b in HOLD)]
# glue "30" + "%" into one word
g = []
for w in cw:
    if w["text"].startswith("%") and g:
        g[-1]["text"] += "%"; g[-1]["end"] = w["end"]
    else:
        g.append(dict(w))
groups, cur = [], []
for w in g:
    if cur and (len(cur) == 3 or w["start"] - cur[-1]["end"] >= 0.15 or cur[-1]["text"][-1] in ".,?!"):
        groups.append(cur); cur = []
    cur.append(w)
if cur: groups.append(cur)
# captions sit under the chin: one line per shot, from the face track (assets/faces.json)
FACES = json.load(open("assets/faces.json"))
SEG_T = []
_t = 0.0
for sg in E["segments"]:
    _d = (sg["out"] - sg["in"]) / sg["speed"]; SEG_T.append((_t, _t + _d)); _t += _d
def cap_top(t):
    a, b = next(((x, y) for x, y in SEG_T if x <= t < y), SEG_T[-1])
    ch = sorted(f[1] for f in FACES if f[1] and a <= f[0] < b)
    if not ch: return 1300
    c = ch[int(len(ch) * 0.85) - 1 if len(ch) > 1 else 0]
    return int(min(max(c + 15, 1250), 1500))
cap_html, cap_js = [], []
for i, gr in enumerate(groups):
    a = max(0.15, gr[0]["start"] - 0.04)
    nxt = groups[i + 1][0]["start"] - 0.04 if i + 1 < len(groups) else DUR
    b = min(max(gr[-1]["end"] + 0.25, a + 0.5), nxt, DUR)
    for h0, h1 in HOLD:
        if a < h0 < b: b = h0
    spans = "".join(
        f'<span class="{"k" if re.sub(r"[^a-z0-9%]+", "", w["text"].lower().replace("’", "'")) in KEY or w["text"].lower().strip(".,?!") in KEY else ""}">{w["text"]}</span> '
        for w in gr)
    cap_html.append(f'    <div id="cg{i}" class="cg" style="top:{cap_top(gr[0]["start"])}px" data-layout-allow-caption-zone>{spans.strip()}</div>')
    cap_js.append(f'    tl.fromTo("#cg{i}", {{opacity:0,scale:.86,y:10}}, {{opacity:1,scale:1,y:0,duration:.12,ease:"back.out(2)"}}, {a:.3f});'
                  f' tl.set("#cg{i}", {{opacity:0,visibility:"hidden"}}, {b:.3f});')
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

# ---- sound effects -------------------------------------------------------------------------------
# (file, picture time, first-transient offset, volume, rate, media-start, duration)
F = 0.033  # sound lands one frame after the picture
SFX = []
def sfx(file, pic, onset, vol, rate=1, mstart=0, dur=None):
    # lighter sound design (the user's note: the voice must always win)
    if file in ("whoosh", "sparkle", "riser", "whoosh-cinematic"): return
    vol = round(vol * {"pop": 0.35, "impact-bass-1": 0.25, "impact-bass-2": 0.25}.get(file, 0.5), 3)
    SFX.append((file, round(pic + F - (onset - mstart) / rate, 3), vol, rate, mstart, dur))
sfx("whoosh", 0.12, 0.065, 0.28)
sfx("pop", t_of("dumb", 3.0), 0.11, 0.55); sfx("pop", t_of("stupid", 3.38), 0.11, 0.5, 1.12)
sfx("whoosh", 4.30, 0.065, 0.3, 1.25)
sfx("impact-bass-1", T_CURVE, 0.045, 0.2)
sfx("whoosh", 10.86, 0.065, 0.3)
for i in range(3): sfx("pop", 10.90 + 0.38 + i * 0.32, 0.11, 0.45, 1 + i * 0.08)
sfx("pop", t_half, 0.11, 0.55)
sfx("whoosh-cinematic", 22.49, 2.503, 0.22, 1, 1.9, 1.3)
sfx("riser", T_SPACED, 3.472, 0.16, 1, 1.0, None)
sfx("impact-bass-2", T_SPACED, 1.986, 0.17, 1, 1.5, None)
sfx("whoosh", 29.67, 0.065, 0.28, 1.25)
sfx("pop", t_of("Let's", 34.08), 0.11, 0.5, 0.9)
sfx("whoosh", 33.07, 0.065, 0.24)
sfx("pop", t_of("manly", 36.58), 0.11, 0.5)
sfx("whoosh", 41.11, 0.065, 0.26, 1.25)
sfx("pop", t30, 0.11, 0.5); sfx("pop", t20, 0.11, 0.5, 1.1)
sfx("pop", t_doesnt, 0.11, 0.5)
sfx("impact-bass-1", T_ACTIVE, 0.045, 0.17, 0.92)
sfx("whoosh-cinematic", 63.34, 2.503, 0.2, 1, 1.9, 1.3)
sfx("click-soft", t_of("channel", 70.95), 0.045, 0.8)
sfx("whoosh", 74.24, 0.065, 0.26, 1.25)
sfx("sparkle", t_clear + 0.3, 0.02, 0.16)
sfx("pop", t_ctrl, 0.11, 0.45, 1.1)
sfx("click-soft", t_nothing + 0.55, 0.045, 0.8)

# ---- index.html ----------------------------------------------------------------------------------
hosts = "\n".join(
    f'      <div id="{sid}" data-composition-id="{sid}" data-composition-src="compositions/{sid}.html" data-start="{s}" data-duration="{d}"'
    f' data-track-index="{3 if z == 10 else 5}" data-track-kind="graphics" data-width="1080" data-height="1920" style="z-index:{z}"></div>'
    for sid, s, d, z in SCENES)
cuts = [("h1", 4.20, 1.28), ("h3", 61.90, 1.44)]
cut_html = "\n".join(
    f'      <video id="cut-{h}" class="clip" src="assets/cut/{h}.webm" data-start="{s}" data-duration="{d}" data-track-index="4" muted playsinline'
    f' data-layout-allow-occlusion style="position:absolute;left:0;top:0;width:1080px;height:1920px;object-fit:cover;z-index:15"></video>'
    for h, s, d in cuts)
def lane_for(i, items):
    return 0
sfx_html = []
lanes = []  # end times per lane
for i, (f, s, vol, rate, ms, dur) in enumerate(sorted(SFX, key=lambda x: x[1])):
    length = dur if dur else None
    est = {"whoosh": 0.575, "pop": 0.72, "impact-bass-1": 2.116, "impact-bass-2": 2.592, "riser": 10.03, "click-soft": 0.366,
           "sparkle": 1.8, "whoosh-cinematic": 5.54}[f]
    end = s + (length if length else (est - ms) / rate)
    lane = next((k for k, e in enumerate(lanes) if e <= s), None)
    if lane is None: lanes.append(end); lane = len(lanes) - 1
    else: lanes[lane] = end
    attrs = f' data-media-start="{ms}"' if ms else ""
    attrs += f' data-duration="{round(length if length else (est - ms) / rate, 3)}"' if f != "riser" else ""
    attrs += f' data-playback-rate="{rate}"' if rate != 1 else ""
    if f == "riser": attrs += ' data-duration="2.5" data-fade-out="0.25"'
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
      <audio id="music" src="assets/music.wav" data-start="0" data-duration="{DUR}" data-track-index="11" data-volume="1"></audio>
{chr(10).join(sfx_html)}
    </div>
    <script>
      window.__timelines = window.__timelines || {{}};
      window.__timelines["main"] = gsap.timeline({{ paused: true }});
    </script>
  </body>
</html>
""")
print(f"{len(SCENES)} scenes, {len(groups)} caption groups, {len(SFX)} sound effects, {DUR}s")
