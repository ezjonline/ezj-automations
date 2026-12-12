#!/usr/bin/env python3
"""Turn one voiceover take per scene into the timeline the Remotion `Vsl` composition reads.

Usage:
    python3 vsl_prep.py <project_dir> <takes_dir> <script.txt>

<takes_dir> holds 01.m4a ... 08.m4a (any audio ffmpeg can read: wav, m4a, mp3, a phone voice memo),
one take per scene. <script.txt> has one line per scene, "NN|the exact words you said".

For every scene it:
  1. converts the take to 48 kHz mono wav in <project_dir>/public/vo/,
  2. runs whisper for word timestamps,
  3. lines the words it heard up with the script (the script spelling wins on screen),
  4. writes <project_dir>/public/timeline.json: scene audio, length in frames, every word with its frame.

Needs ffmpeg and whisper on the PATH (brew install ffmpeg, pip install openai-whisper).
"""
import difflib
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

FPS = 30
TAIL = 0.25  # seconds of air after each line, short so the edit keeps moving


def norm(w: str) -> str:
    return re.sub(r"[^a-z0-9']", "", w.lower())


def duration(p: Path) -> float:
    out = subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                   "-of", "csv=p=0", str(p)])
    return float(out)


def whisper_words(wav: Path) -> list[dict]:
    with tempfile.TemporaryDirectory() as td:
        subprocess.run(["whisper", str(wav), "--model", "base", "--language", "en",
                        "--word_timestamps", "True", "--output_format", "json",
                        "--output_dir", td], check=True, capture_output=True)
        data = json.loads((Path(td) / (wav.stem + ".json")).read_text())
    return [{"w": w["word"].strip(), "s": w["start"], "e": w["end"]}
            for seg in data["segments"] for w in seg.get("words", [])]


def align(script: str, heard: list[dict], total: float) -> list[dict]:
    toks = script.split()
    a = [norm(t) for t in toks]
    b = [norm(h["w"]) for h in heard]
    times: list = [None] * len(toks)
    for blk in difflib.SequenceMatcher(None, a, b, autojunk=False).get_matching_blocks():
        for k in range(blk.size):
            h = heard[blk.b + k]
            times[blk.a + k] = (h["s"], h["e"])
    # Words whisper missed (numbers read out, misheard words) are spread evenly
    # between their nearest timed neighbours.
    i = 0
    while i < len(toks):
        if times[i] is not None:
            i += 1
            continue
        j = i
        while j < len(toks) and times[j] is None:
            j += 1
        lo = times[i - 1][1] if i > 0 else 0.0
        hi = times[j][0] if j < len(toks) else total
        step = max(hi - lo, 0.01) / (j - i)
        for k in range(i, j):
            times[k] = (lo + step * (k - i), lo + step * (k - i + 1))
        i = j
    return [{"w": t, "s": round(s * FPS), "e": round(e * FPS)} for t, (s, e) in zip(toks, times)]


def main() -> None:
    if len(sys.argv) != 4:
        sys.exit(__doc__)
    project, takes, script = (Path(x).expanduser().resolve() for x in sys.argv[1:])
    lines = {}
    for row in script.read_text().splitlines():
        if "|" in row:
            n, t = row.split("|", 1)
            lines[n.strip().zfill(2)] = t.strip()
    if len(lines) != 8:
        print(f"note: {len(lines)} scenes in the script, the composition is built for 8")
    out_dir = project / "public"
    (out_dir / "vo").mkdir(parents=True, exist_ok=True)
    scenes = []
    for n in sorted(lines):
        src = next((p for p in takes.iterdir() if p.stem.zfill(2) == n and not p.name.startswith(".")), None)
        if src is None:
            sys.exit(f"missing take {n} in {takes}")
        wav = out_dir / "vo" / f"{n}.wav"
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(src), "-ar", "48000",
                        "-ac", "1", str(wav)], check=True)
        d = duration(wav)
        words = align(lines[n], whisper_words(wav), d)
        scenes.append({"id": n, "audio": f"vo/{n}.wav", "frames": round((d + TAIL) * FPS), "words": words})
        print(f"scene {n}: {d:.2f}s, {len(words)} words")
    total = sum(s["frames"] for s in scenes)
    (out_dir / "timeline.json").write_text(json.dumps({"fps": FPS, "frames": total, "scenes": scenes}, indent=1))
    print(f"timeline: {total} frames ({total / FPS:.1f}s) -> {out_dir / 'timeline.json'}")


if __name__ == "__main__":
    main()
