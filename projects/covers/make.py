"""Thumbnail covers (1080x1920) for TikTok / Reels / Shorts, in the same look as the edits.
Usage: python3 make.py NAME  -> writes NAME/index.html (frame grab + title), then snapshot it with HyperFrames.
Text stays inside the centre 3:4 crop (y 240-1680) that TikTok's profile grid shows.
"""
import sys, os, shutil, subprocess
BASE = """<!DOCTYPE html><html><head><meta charset="utf-8"><style>
html,body{margin:0;background:#000;}
#root{position:relative;width:1080px;height:1920px;overflow:hidden;font-family:Inter,sans-serif;color:#fff;}
.bg{position:absolute;inset:0;width:1080px;height:1920px;object-fit:cover;}
.shade{position:absolute;left:0;right:0;}
.eyebrow{font:600 30px 'JetBrains Mono',monospace;letter-spacing:.22em;text-transform:uppercase;color:#CFE6FF;}
.eyebrow i{display:inline-block;width:14px;height:14px;border-radius:50%;background:#4DA3FF;margin-right:14px;vertical-align:2px;}
.big{font:900 200px/0.95 Inter,sans-serif;letter-spacing:-.05em;white-space:nowrap;filter:drop-shadow(0 14px 30px rgba(0,0,0,.45));}
.grad{background:linear-gradient(180deg,#FFFFFF 0%,#CFE6FF 45%,#4DA3FF 100%);-webkit-background-clip:text;background-clip:text;color:transparent;}
.serif{font-family:'Playfair Display',serif;font-style:italic;font-weight:700;color:#4DA3FF;}
.card{position:absolute;left:60px;right:60px;padding:40px 44px;border-radius:44px;background:rgba(22,22,26,.72);
  border:1.5px solid rgba(255,255,255,.18);box-shadow:0 24px 60px rgba(0,0,0,.35);backdrop-filter:blur(26px);}
.head{font:800 76px/1.05 Inter,sans-serif;letter-spacing:-.02em;}
.pill{display:inline-block;padding:14px 26px;border-radius:999px;font:800 34px Inter,sans-serif;margin:22px 12px 0 0;}
.handle{position:absolute;left:0;right:0;text-align:center;font:700 32px Inter,sans-serif;color:rgba(255,255,255,.85);text-shadow:0 2px 10px rgba(0,0,0,.6);}
</style></head><body>
<div id="root" data-composition-id="cover" data-start="0" data-duration="1" data-width="1080" data-height="1920">
  <img id="bg" class="clip bg" src="assets/bg.jpg" data-start="0" data-duration="1" data-track-index="0">
  <div id="fg" class="clip" data-start="0" data-duration="1" data-track-index="1" style="position:absolute;inset:0">
__BODY__
  </div>
</div>
<script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
<script>window.__timelines=window.__timelines||{};window.__timelines["cover"]=gsap.timeline({paused:true});</script>
</body></html>"""

COVERS = {
  "results-glowup": ("../results-glowup/assets/base.mp4", 8.5, """
    <div class="shade" style="top:0;height:760px;background:linear-gradient(180deg,rgba(0,0,0,.55),rgba(0,0,0,0))"></div>
    <div class="shade" style="top:1300px;height:620px;background:linear-gradient(0deg,rgba(0,0,0,.55),rgba(0,0,0,0))"></div>
    <div style="position:absolute;top:290px;left:0;right:0;text-align:center">
      <div class="eyebrow"><i></i>First year &rarr; final year</div>
      <div class="big" style="margin-top:18px;font-size:165px"><span style="color:#E9E9EE;opacity:.9">66%</span><span style="font-size:115px;color:#fff;vertical-align:24px;margin:0 14px">&rarr;</span><span class="grad">84%</span></div>
    </div>
    <div class="card" style="top:1370px">
      <div class="head">How I got <span class="serif">distinctions</span><br>at varsity.</div>
      <span class="pill" style="background:#F5B300;color:#111">4 rules for first years</span>
    </div>
    <div class="handle" style="top:1700px">@mulanga_mj</div>"""),
  "skincare-forgetting-curve": ("../skincare-forgetting-curve/assets/base.mp4", 28.5, """
    <div class="shade" style="top:0;height:700px;background:linear-gradient(180deg,rgba(0,0,0,.6),rgba(0,0,0,0))"></div>
    <div class="shade" style="top:1250px;height:670px;background:linear-gradient(0deg,rgba(0,0,0,.6),rgba(0,0,0,0))"></div>
    <div style="position:absolute;top:236px;left:0;right:0;text-align:center">
      <div style="font:800 72px Inter,sans-serif;letter-spacing:-.02em;text-shadow:0 6px 24px rgba(0,0,0,.5)">Why you</div>
      <div class="big grad" style="font-size:200px;margin-top:-6px">FORGET</div>
      <div class="serif" style="font-size:80px;color:#fff;margin-top:2px;text-shadow:0 6px 24px rgba(0,0,0,.5)">what you study</div>
    </div>
    <div class="card" style="top:1330px">
      <div class="eyebrow"><i></i>The forgetting curve</div>
      <svg width="900" height="200" viewBox="0 0 900 200" style="display:block;margin-top:18px">
        <line x1="20" y1="180" x2="880" y2="180" stroke="rgba(255,255,255,.25)" stroke-width="3"/>
        <path d="M20 20 C 90 20, 150 105, 230 112 S 480 150, 600 156 S 800 164, 880 166" fill="none" stroke="#4DA3FF" stroke-width="10" stroke-linecap="round"/>
        <circle cx="230" cy="112" r="14" fill="#FF4D55"/>
        <text x="258" y="96" fill="#fff" font-family="Inter" font-weight="800" font-size="40">1 hour: half gone</text>
      </svg>
    </div>
    <div class="handle" style="top:1700px">@mulanga_mj</div>"""),
}
name = sys.argv[1]; src, t, body = COVERS[name]
os.makedirs(f"{name}/assets", exist_ok=True)
for f in ("hyperframes.json", "package.json"): shutil.copy(f"../results-glowup/{f}", f"{name}/{f}")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(t), "-i", src, "-frames:v", "1", "-q:v", "2", f"{name}/assets/bg.jpg"], check=True)
open(f"{name}/index.html", "w").write(BASE.replace("__BODY__", body))
print("wrote", name)
