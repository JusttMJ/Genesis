"""Cut the raw video into the edit's base footage and mastered voice, and map word timings onto the new timeline."""
import json, subprocess, sys
SRC = "../../references/ref-b.mp4"
VOX = sys.argv[1]  # demucs vocals stem (44.1k stereo wav)
# (in, out, speed, keep_voice)
SEGS = [
    (0.00, 5.48, 1, True),    # hook: cram, not dumb, forgetting curve
    (5.52, 7.80, 1, True),    # wash my face as I explain
    (7.80, 10.90, 1, True),   # the book
    (11.10, 13.95, 1, True),  # the products
    (15.30, 24.08, 1, True),  # the curve, Ebbinghaus, lose half in an hour
    (26.40, 29.50, 1.6, False),  # montage: scrubbing
    (29.58, 30.12, 1, True),  # "Now,"
    (32.85, 37.55, 1, True),  # spaced repetition
    (39.90, 43.30, 1, True),  # moisturizer to camera, "let's go in with the oil moisturizer"
    (43.30, 45.20, 2, False), # montage
    (45.20, 45.66, 1, True),  # "Let's go."
    (45.66, 48.74, 2, False), # montage
    (48.76, 53.85, 1, True),  # manly way, oil by my nose
    (58.45, 69.20, 1, True),  # 30%, 20%, broken telephone
    (69.50, 80.98, 1, True),  # learn smart, active recall
    (81.45, 89.60, 1, True),  # YouTube CTA
    (89.95, 92.70, 1, True),  # thank CeraVe
    (94.80, 99.95, 1, True),  # clear skin, nothing more to ask for
]
# Lip sync: every piece is cut on whole frames and the voice at exactly the same sample
# (44100 / 30 = 1470 samples a frame), so picture and voice can't drift apart across cuts.
import math
FPS, SPF = 30, 1470
snapped = []
for a, b, s, keep in SEGS:
    # the same frames v1's picture used (first frame at or after each cut), so the graphics still line up
    fs, fe = int(math.ceil(a * FPS - 1e-6)), int(math.ceil(b * FPS - 1e-6))
    snapped.append((fs, fe, s, keep))
SEGS = [(fs / FPS, fe / FPS, s, k) for fs, fe, s, k in snapped]
words = json.load(open("../../references/ref-b.words.json"))["words"]
vf, af, out, t = [], [], [], 0.0
for i, ((a, b, s, keep), (fs, fe, _, _)) in enumerate(zip(SEGS, snapped)):
    d = round((fe - fs) / s) / FPS
    n_out = round((fe - fs) / s)
    sel = "" if s == 1 else f",select='lt(mod(n*{n_out},{fe-fs}),{n_out})'"   # keep exactly n_out evenly spaced frames
    vf.append(f"[0:v]trim=start_frame={fs}:end_frame={fe}{sel},setpts=N/{FPS}/TB,trim=end_frame={n_out}[v{i}]")
    if keep:
        af.append(f"[1:a]atrim=start_sample={fs*SPF}:end_sample={fe*SPF},asetpts=PTS-STARTPTS,afade=t=in:d=0.008,afade=t=out:st={d-0.010:.4f}:d=0.010[a{i}]")
    else:
        af.append(f"anullsrc=r=44100:cl=stereo,atrim=0:{d:.4f}[a{i}]")
    for w in words:
        if keep and w["start"] >= a - 0.02 and w["end"] <= b + 0.05:
            out.append({"text": w["word"].strip(), "start": round(t + (w["start"] - a) / s, 3), "end": round(t + (min(w["end"], b) - a) / s, 3), "seg": i})
    t += d
n = len(SEGS)
grade = "tpad=stop_mode=clone:stop_duration=1.8,scale=1080:1920:flags=lanczos,unsharp=5:5:0.5,eq=contrast=1.07:saturation=1.1:gamma=0.98,colorbalance=rm=0.025:bm=-0.025,format=yuv420p"
fc = ";".join(vf + af) + ";" + "".join(f"[v{i}]" for i in range(n)) + f"concat=n={n}:v=1:a=0,{grade}[vo];" + "".join(f"[a{i}]" for i in range(n)) + f"concat=n={n}:v=0:a=1[ao]"
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", SRC, "-i", VOX, "-filter_complex", fc,
                "-map", "[vo]", "-an", "-c:v", "libx264", "-crf", "16", "-preset", "medium", "-g", "30", "-r", "30", "assets/base.mp4",
                "-map", "[ao]", "-c:a", "pcm_s16le", "assets/voice-raw.wav"], check=True)
json.dump({"duration": round(t, 3), "segments": [{"in": a, "out": b, "speed": s, "voice": k} for a, b, s, k in SEGS], "words": out}, open("assets/edit.json", "w"), indent=1)
print(f"duration {t:.2f}s, {len(out)} words")
