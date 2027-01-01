"""Cut the talking head for retention with picture and voice locked together.

Every piece is cut on whole frames (30 fps) and the voice is cut at exactly the same
sample (44100 / 30 = 1470 samples a frame), so lips and voice can never drift apart.
Pauses longer than MAXGAP inside a kept phrase are shortened to KEEPGAP.
Usage: python3 scripts/cut.py <cfr source.mov> <vocals.wav> <words.json>
"""
import json, subprocess, sys, numpy as np, soundfile as sf
SRC, VOX, WORDS = sys.argv[1:4]
FPS, SPF = 30, 1470
MAXGAP, KEEPGAP = 0.30, 0.16
# (source in, source out, label) in output order; only silences get shortened
SEGS = [(0.00, 185.00, "all")]   # every spoken line, in the original order (the user's note: keep the personality)
a, sr = sf.read(VOX); a = a.mean(1) if a.ndim > 1 else a
assert sr == 44100
hop = 441; env = np.array([np.sqrt(np.mean(a[i:i + hop] ** 2)) for i in range(0, len(a) - hop, hop)])
db = 20 * np.log10(env + 1e-9); thr = np.percentile(db[db > -60], 60) - 24   # silence threshold
silent = db < thr
def quiet_near(t, lo, hi):
    """the quietest 10 ms point within [t+lo, t+hi]"""
    i0, i1 = max(0, int((t + lo) * 100)), min(len(db) - 1, int((t + hi) * 100))
    return (i0 + int(np.argmin(db[i0:i1 + 1]))) / 100 if i1 > i0 else t
pieces = []
for s, e, lab in SEGS:
    s = quiet_near(s, -0.06, 0.03); e = quiet_near(e, -0.03, 0.08)
    # shorten long pauses inside the phrase
    cur = s; i = int(s * 100) + 3
    while i < int(e * 100) - 3:
        if silent[i]:
            j = i
            while j < int(e * 100) and silent[j]: j += 1
            if (j - i) / 100 > MAXGAP:
                pieces.append((cur, i / 100 + KEEPGAP / 2, lab)); cur = j / 100 - KEEPGAP / 2
            i = j
        else: i += 1
    pieces.append((cur, e, lab))
frames = []
for s, e, lab in pieces:
    fs, fe = int(np.floor(s * FPS)), int(np.ceil(e * FPS))
    if frames and frames[-1][2] == lab and fs - frames[-1][1] <= 1: frames[-1] = (frames[-1][0], fe, lab)
    elif fe - fs >= 2: frames.append((fs, fe, lab))
vf, af, cat = [], [], ""
for k, (fs, fe, lab) in enumerate(frames):
    d = (fe - fs) / FPS
    vf.append(f"[0:v]trim=start_frame={fs}:end_frame={fe},setpts=PTS-STARTPTS[v{k}]")
    af.append(f"[1:a]atrim=start_sample={fs*SPF}:end_sample={fe*SPF},asetpts=PTS-STARTPTS,"
              f"afade=t=in:d=0.008,afade=t=out:st={d-0.010:.4f}:d=0.010[a{k}]")
    cat += f"[v{k}][a{k}]"
fc = ";".join(vf + af) + f";{cat}concat=n={len(frames)}:v=1:a=1[vc][ac];" \
     "[vc]scale=1080:1920:flags=lanczos,unsharp=5:5:0.45,eq=contrast=1.05:saturation=1.06,format=yuv420p,tpad=stop_mode=clone:stop_duration=1.5[vo]"
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", SRC, "-i", VOX, "-filter_complex", fc,
                "-map", "[vo]", "-r", "30", "-c:v", "libx264", "-crf", "16", "-preset", "fast", "-g", "30", "assets/base.mp4",
                "-map", "[ac]", "-c:a", "pcm_s16le", "assets/voice-raw.wav"], check=True)
# map words to output time
W = json.load(open(WORDS)); W = W["words"] if isinstance(W, dict) else W
out, t, segs = [], 0.0, []
for fs, fe, lab in frames:
    s, e = fs / FPS, fe / FPS
    segs.append({"in": s, "out": e, "at": round(t, 3), "label": lab})
    for w in W:
        mid = min(w["start"] + 0.06, (w["start"] + w["end"]) / 2)
        if s <= mid < e:
            out.append({"word": w["word"].strip(), "start": round(t + max(0, w["start"] - s), 3),
                        "end": round(t + min(e, w["end"]) - s, 3), "label": lab})
    t += e - s
json.dump({"duration": round(t, 3), "segments": segs, "words": out}, open("assets/edit.json", "w"), indent=1)
print(f"{len(frames)} pieces, {t:.2f}s of {len(W)} words kept {len(out)}")
