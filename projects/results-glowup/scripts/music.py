"""Music arc for the results video, placed on the cut's words and ducked under the voice.
Writes assets/music.wav. Sections: (track, source start, output start, output end, fade in, fade out[, loop_len])
"""
import subprocess, json, sys
DUR = float(sys.argv[1]); GAIN = float(sys.argv[2]) if len(sys.argv) > 2 else 8
B = "assets/bgm/bgm_00{}.wav"
SECTIONS = [
    (2, 0.00, 0.00, 17.35, 0.0, 0.25, None),     # hook + intro: suspense pulse, rising
    (4, 0.00, 19.83, 36.30, 0.0, 0.35, None),    # "final year" drop (its first hit, 0.975 s in, lands on "final"), decays into Thanos
    (1, 0.89, 36.58, 63.30, 0.0, 0.30, None),    # rule 1: 143 bpm trap
    (5, 5.39, 64.40, 82.80, 0.0, 0.40, None),    # rule 2: build, drop on "the partying has to stop"
    (7, 2.66, 82.90, 111.60, 0.0, 0.35, 14.864), # rule 3: 129 bpm electronic, 8-bar loop
    (6, 0.82, 111.80, 120.70, 0.0, 0.30, None),  # YouTube plug: short trap loop
    (3, 0.70, 123.10, 157.30, 0.0, 0.40, None),  # rule 4 (after the "number three" gag): hip-hop groove
    (1, 10.08, 158.70, 171.50, 0.0, 0.02, None), # golden rules -> follow: trap, hard stop before "Dear Lord"
]
inputs, parts = [], []
for k, (n, ss, a, b, fi, fo, loop) in enumerate(SECTIONS):
    d = b - a
    inputs += ["-i", B.format(n)]
    if loop:
        chain = f"[{k}:a]aformat=sample_rates=48000:channel_layouts=stereo,atrim={ss}:{ss+loop},asetpts=PTS-STARTPTS,aloop=loop=-1:size={int(loop*48000)},atrim=0:{d:.3f}"
    else:
        chain = f"[{k}:a]aformat=sample_rates=48000:channel_layouts=stereo,atrim={ss}:{ss+d:.3f},asetpts=PTS-STARTPTS"
    chain += f",loudnorm=I=-20:TP=-3:LRA=11,afade=t=in:d={max(fi,0.012)},afade=t=out:st={d-max(fo,0.015):.3f}:d={max(fo,0.015)}"
    chain += f",adelay={int(a*1000)}|{int(a*1000)},apad=whole_dur={DUR}[m{k}]"
    parts.append(chain)
n = len(SECTIONS)
fc = ";".join(parts) + ";" + "".join(f"[m{k}]" for k in range(n)) + f"amix=inputs={n}:normalize=0,atrim=0:{DUR}[mix];" \
     f"[{n}:a]aformat=sample_rates=48000:channel_layouts=stereo,apad=whole_dur={DUR}[sc];" \
     f"[mix][sc]sidechaincompress=threshold=0.02:ratio=9:attack=12:release=380:knee=4,volume={GAIN}dB[out]"
subprocess.run(["ffmpeg", "-v", "error", "-y", *inputs, "-i", "assets/voice.wav", "-filter_complex", fc,
                "-map", "[out]", "-ar", "48000", "-c:a", "pcm_s16le", "assets/music.wav"], check=True)
print("music.wav written")
