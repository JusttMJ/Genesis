"""One music bed for the whole results video, kept well under the voice (the user's note: the message comes first).
Track: HeyGen bgm_010, "upbeat energetic motivational beat, modern educational", 120 BPM.
Arc: muffled (low-passed) under the hook so it builds, opens up fully on "final year", steady after,
stops dead before "Dear Lord". Writes assets/music.wav.
Usage: python3 scripts/music.py DUR [LEVEL_LUFS]
"""
import subprocess, sys
DUR = float(sys.argv[1]); LEVEL = float(sys.argv[2]) if len(sys.argv) > 2 else -20
SRC = "assets/bgm/bgm_010.wav"
OPEN, STOP = 19.83, 171.45          # "final" (results reveal) and just before "Dear Lord"
LOOP_A, LOOP_B = 1.0, 33.0          # 64 beats at 120 BPM, so the loop seam lands on the beat
fc = (
    f"[0:a]aformat=sample_rates=48000:channel_layouts=stereo,atrim=0:{LOOP_A},asetpts=PTS-STARTPTS[intro];"
    f"[0:a]aformat=sample_rates=48000:channel_layouts=stereo,atrim={LOOP_A}:{LOOP_B},asetpts=PTS-STARTPTS,"
    f"aloop=loop=-1:size={int((LOOP_B-LOOP_A)*48000)}[loop];"
    f"[intro][loop]concat=n=2:v=0:a=1,atrim=0:{STOP},asetpts=PTS-STARTPTS,"
    # leave room for the voice: dip the music where speech sits
    f"equalizer=f=1000:t=q:w=1.2:g=-3,equalizer=f=2600:t=q:w=1.4:g=-6,equalizer=f=5000:t=q:w=1.5:g=-2,"
    f"loudnorm=I={LEVEL}:TP=-6:LRA=11,asplit[a][b];"
    # muffled layer for the build, full layer opens on "final"
    f"[a]lowpass=f=550,lowpass=f=550,volume='if(lt(t,{OPEN-4}),1,if(lt(t,{OPEN}),1-(t-{OPEN-4})/4,0))':eval=frame[muf];"
    f"[b]volume='if(lt(t,{OPEN-4}),0,if(lt(t,{OPEN}),pow((t-{OPEN-4})/4,2),1))':eval=frame[full];"
    f"[muf][full]amix=inputs=2:normalize=0,afade=t=in:d=0.4,afade=t=out:st={STOP-0.06}:d=0.06,apad=whole_dur={DUR}[mus];"
    # duck further whenever the voice speaks
    f"[1:a]aformat=sample_rates=48000:channel_layouts=stereo,apad=whole_dur={DUR}[sc];"
    f"[mus][sc]sidechaincompress=threshold=0.03:ratio=3:attack=20:release=500:knee=6[out]"
)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", SRC, "-i", "assets/voice.wav", "-filter_complex", fc,
                "-map", "[out]", "-t", str(DUR), "-ar", "48000", "-c:a", "pcm_s16le", "assets/music.wav"], check=True)
print("music.wav written")
