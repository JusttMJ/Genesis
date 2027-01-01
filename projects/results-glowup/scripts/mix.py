"""Mix the soundtrack straight from index.html's <audio> tags (voice, music, sound effects), master it to
-14 LUFS / -1.5 dBTP and put it on an already-rendered picture. Lets a sound-only change skip the video render.
Usage: python3 scripts/mix.py PICTURE.mp4 OUT.mp4
"""
import re, subprocess, sys, json
pic, out = sys.argv[1], sys.argv[2]
html = open("index.html").read()
tags = re.findall(r"<audio ([^>]*)></audio>", html)
A = lambda t, k, d=None: (re.search(rf'{k}="([^"]*)"', t) or [None, d])[1]
inputs, chains = [], []
DUR = float(re.search(r'data-composition-id="[^"]*"[^>]*data-duration="([\d.]+)"', html).group(1)) if re.search(r'data-composition-id="[^"]*"[^>]*data-duration="([\d.]+)"', html) else 176.4
for i, t in enumerate(tags):
    src, start, dur = A(t, "src"), float(A(t, "data-start", 0)), float(A(t, "data-duration"))
    vol, rate, ms = float(A(t, "data-volume", 1)), float(A(t, "data-playback-rate", 1)), float(A(t, "data-media-start", 0))
    inputs += ["-i", src]
    c = f"[{i}:a]aformat=sample_rates=48000:channel_layouts=stereo,atrim={ms}:{ms + dur * rate:.4f},asetpts=PTS-STARTPTS"
    if rate != 1: c += f",atempo={rate}"
    c += f",volume={vol},adelay={int(round(start * 1000))}|{int(round(start * 1000))}[s{i}]"
    chains.append(c)
n = len(tags)
fc = ";".join(chains) + ";" + "".join(f"[s{i}]" for i in range(n)) + f"amix=inputs={n}:normalize=0,atrim=0:{DUR},apad=whole_dur={DUR}[mix]"
subprocess.run(["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex", fc, "-map", "[mix]", "-c:a", "pcm_s24le", "-ar", "48000", "renders/mix.wav"], check=True)
m = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", "renders/mix.wav", "-af", "loudnorm=I=-14:TP=-1.5:LRA=7:print_format=json", "-f", "null", "-"], capture_output=True, text=True).stderr
d = json.loads(m[m.rindex("{"):m.rindex("}") + 1])
ln = f"loudnorm=I=-14:TP=-1.5:LRA=7:measured_I={d['input_i']}:measured_TP={d['input_tp']}:measured_LRA={d['input_lra']}:measured_thresh={d['input_thresh']}:offset={d['target_offset']}:linear=true"
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", pic, "-i", "renders/mix.wav", "-map", "0:v", "-map", "1:a", "-c:v", "copy",
                "-af", f"{ln},alimiter=limit=0.84:level=false", "-ar", "48000", "-c:a", "aac", "-b:a", "256k", "-shortest", "-movflags", "+faststart", out], check=True)
print(f"{n} sounds mixed -> {out}")
