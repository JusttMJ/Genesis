#!/usr/bin/env bash
# Music bed for the edit: soft piano under the intro, silence at the turn, lo-fi beat dropping on "spaced repetition",
# ducked under the voice with a side-chain, fading under the follow card. Writes assets/music.wav.
set -euo pipefail
DUR=${DUR:-81.19}        # film length
DROP=${DROP:-28.48}      # output time the beat's first hit lands on
BEAT_IN=11.285           # the beat track's first strong hit
GAIN=${GAIN:-8}          # dB trim on the finished bed
ffmpeg -v error -y -i assets/bgm/intro-piano.wav -i assets/bgm/beat-lofi.wav -i assets/voice.wav -filter_complex "
[0:a]aformat=sample_rates=48000:channel_layouts=stereo,atrim=0:24.5,afade=t=in:d=0.4,afade=t=out:st=23.55:d=0.9,loudnorm=I=-20:TP=-3:LRA=11,apad=whole_dur=$DUR[a];
[1:a]aformat=sample_rates=48000:channel_layouts=stereo,atrim=$(python3 -c "print($BEAT_IN-0.02)"):$(python3 -c "print(round($BEAT_IN+$DUR-$DROP,3))"),asetpts=PTS-STARTPTS,loudnorm=I=-20:TP=-3:LRA=11,afade=t=out:st=$(python3 -c "print(round($DUR-$DROP-2.6,3))"):d=2.6,adelay=$(python3 -c "print(int(($DROP-0.02)*1000))")|$(python3 -c "print(int(($DROP-0.02)*1000))"),apad=whole_dur=$DUR[b];
[a][b]amix=inputs=2:normalize=0,atrim=0:$DUR[m];
[2:a]aformat=sample_rates=48000:channel_layouts=stereo,apad=whole_dur=$DUR,asplit=2[sc][vo];
[m][sc]sidechaincompress=threshold=0.02:ratio=9:attack=12:release=420:knee=4,volume=${GAIN}dB[out];
[vo]anullsink" -map "[out]" -ar 48000 -c:a pcm_s16le assets/music.wav
