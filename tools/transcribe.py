"""Transcribe a video or audio file with faster-whisper.

Writes three files next to --out (default: the input's name in the same folder):
  <out>.srt         subtitles in short caption chunks (default 3 words)
  <out>.words.json  every word with start/end times, for Remotion or HyperFrames
  <out>.txt         the plain transcript

Usage:
  python3 tools/transcribe.py raw/take.mp4
  python3 tools/transcribe.py raw/take.mp4 --model medium --language en --max-words 2
"""

import argparse
import json
import os
import subprocess
import tempfile
import wave

import numpy as np
from faster_whisper import WhisperModel


def load_audio(path):
    """Decode any media file to 16 kHz mono with ffmpeg."""
    with tempfile.TemporaryDirectory() as tmp:
        wav = os.path.join(tmp, "audio.wav")
        subprocess.run(
            ["ffmpeg", "-v", "error", "-y", "-i", path, "-ac", "1", "-ar", "16000", wav],
            check=True,
        )
        with wave.open(wav) as w:
            raw = w.readframes(w.getnframes())
    return np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0


def timestamp(seconds):
    ms = round(seconds * 1000)
    h, ms = divmod(ms, 3_600_000)
    m, ms = divmod(ms, 60_000)
    s, ms = divmod(ms, 1000)
    return f"{h:02}:{m:02}:{s:02},{ms:03}"


def chunk_words(words, max_words):
    """Group words into caption chunks; break early at sentence ends and pauses."""
    chunks, current = [], []
    for i, word in enumerate(words):
        current.append(word)
        text = word["word"].strip()
        next_gap = words[i + 1]["start"] - word["end"] if i + 1 < len(words) else 0
        if len(current) >= max_words or text.endswith((".", "?", "!", ",")) or next_gap > 0.4:
            chunks.append(current)
            current = []
    if current:
        chunks.append(current)
    return chunks


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("input")
    parser.add_argument("--out", help="output path without extension")
    parser.add_argument("--model", default="small", help="tiny, base, small, medium, large-v3 (default: small)")
    parser.add_argument("--language", default=None, help="e.g. en; detected when left out")
    parser.add_argument("--max-words", type=int, default=3, help="words per caption chunk (default: 3)")
    args = parser.parse_args()

    out = args.out or os.path.splitext(args.input)[0]
    model = WhisperModel(args.model, device="cpu", compute_type="int8")
    segments, info = model.transcribe(load_audio(args.input), language=args.language, word_timestamps=True)

    words = []
    for segment in segments:
        for w in segment.words or []:
            words.append({"word": w.word.strip(), "start": round(w.start, 3), "end": round(w.end, 3)})

    with open(out + ".words.json", "w") as f:
        json.dump({"language": info.language, "words": words}, f, indent=1)

    chunks = chunk_words(words, args.max_words)
    with open(out + ".srt", "w") as f:
        for n, chunk in enumerate(chunks, 1):
            text = " ".join(w["word"] for w in chunk)
            end = chunk[-1]["end"]
            # Hold the caption until the next one starts, so short gaps don't flash empty.
            if n < len(chunks) and chunks[n][0]["start"] - end < 0.8:
                end = chunks[n][0]["start"]
            f.write(f"{n}\n{timestamp(chunk[0]['start'])} --> {timestamp(end)}\n{text}\n\n")

    with open(out + ".txt", "w") as f:
        f.write(" ".join(w["word"] for w in words) + "\n")

    print(f"{len(words)} words ({info.language}) -> {out}.srt, {out}.words.json, {out}.txt")


if __name__ == "__main__":
    main()
