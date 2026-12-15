#!/usr/bin/env python3
"""Render one vertical call reel (1080x1920) from a call recording and a spec file.

Usage:
    python3 render_reel.py spec.json out.mp4

Needs ffmpeg on the PATH and Pillow (pip install pillow). Nothing is uploaded anywhere.

Spec (JSON):
{
  "source": "call.mp4",                     the call recording
  "segments": [[1990.0, 2019.9]],           source seconds to keep, in order (one or more)
  "top":    {"crop": "w:h:x:y"},            your tile in the source frame
  "bottom": {"crop": "w:h:x:y", "blur": true},  the other person's tile. blur defaults to true
  "words": "window.json",                   whisper JSON with word timestamps
  "words_offset": 1988.0,                   source second where that whisper file starts
  "context": {
    "kicker": "Sales call with a med spa owner",
    "headline": "Why their ads stopped working",
    "top_tag": "Alex, runs a marketing agency",
    "bottom_tag": "Med spa owner"
  },
  "stickers": [{"text": "This is the real problem", "start": 4.0, "end": 7.0, "zone": "top"}],
  "accent": "#F47B20",                      the spoken word color in captions
  "font": "/path/to/Bold.ttf"               optional, a bold font file
}

Sticker start and end are seconds on the reel clock (0 is the first frame).
"""
import json
import os
import re
import subprocess
import sys
import tempfile

from PIL import Image, ImageDraw, ImageFont

W, H = 1080, 1920
HEADER = 260
TILE = (H - HEADER) // 2          # 830
SEAM = HEADER + TILE              # 1090
FPS = 30

FONT_CANDIDATES = [
    ("/System/Library/Fonts/HelveticaNeue.ttc", 1),
    ("/System/Library/Fonts/Helvetica.ttc", 1),
    ("C:/Windows/Fonts/arialbd.ttf", 0),
    ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 0),
    ("/usr/share/fonts/dejavu/DejaVuSans-Bold.ttf", 0),
]


def font(size, spec):
    if spec.get("font"):
        return ImageFont.truetype(spec["font"], size)
    for path, index in FONT_CANDIDATES:
        if os.path.exists(path):
            return ImageFont.truetype(path, size, index=index)
    sys.exit("No bold font found. Add \"font\": \"/path/to/a/Bold.ttf\" to the spec.")


def hex_rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def text_w(draw, text, f):
    return draw.textlength(text, font=f)


def pill_png(path, runs, f, fg_bg, pad=(22, 12), radius=14):
    """runs: list of (text, rgb). Draws one line on a rounded pill, returns (w, h)."""
    probe = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
    full = "".join(t for t, _ in runs)
    asc, desc = f.getmetrics()
    tw = int(text_w(probe, full, f))
    w, h = tw + pad[0] * 2, asc + desc + pad[1] * 2
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([0, 0, w - 1, h - 1], radius=radius, fill=fg_bg)
    x = pad[0]
    for t, rgb in runs:
        d.text((x, pad[1]), t, font=f, fill=rgb)
        x += text_w(d, t, f)
    img.save(path)
    return w, h


def wrap(words, f, max_w):
    probe = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
    lines, cur = [], []
    for w in words:
        trial = " ".join(cur + [w])
        if cur and text_w(probe, trial, f) > max_w:
            lines.append(cur)
            cur = [w]
        else:
            cur.append(w)
    if cur:
        lines.append(cur)
    return lines


def balanced(words, f, max_w):
    """Headline wrap: one line if it fits, else two lines of similar width."""
    probe = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
    if text_w(probe, " ".join(words), f) <= max_w:
        return [words]
    best = None
    for i in range(1, len(words)):
        a, b = words[:i], words[i:]
        m = max(text_w(probe, " ".join(a), f), text_w(probe, " ".join(b), f))
        if m <= max_w and (best is None or m < best[0]):
            best = (m, [a, b])
    return best[1] if best else wrap(words, f, max_w)


def load_words(spec):
    data = json.load(open(spec["words"]))
    off = float(spec.get("words_offset", 0))
    out = []
    for seg in data.get("segments", []):
        for w in seg.get("words", []):
            t = w["word"].strip()
            if t:
                out.append((off + float(w["start"]), off + float(w["end"]), t))
    return out


def to_reel_clock(words, segments):
    """Map source-time words onto the reel clock, dropping words outside the kept segments."""
    out, base = [], 0.0
    for a, b in segments:
        for s, e, t in words:
            if s >= a - 0.05 and e <= b + 0.15:
                out.append((max(0.0, s - a) + base, min(e, b) - a + base, t))
        base += b - a
    return out, base


def caption_lines(words, max_words=5, max_dur=2.0):
    lines, cur = [], []
    for w in words:
        if cur and (len(cur) >= max_words or w[1] - cur[0][0] > max_dur):
            lines.append(cur)
            cur = []
        cur.append(w)
        if re.search(r"[.?!]$", w[2]):
            lines.append(cur)
            cur = []
    if cur:
        lines.append(cur)
    return lines


def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    spec = json.load(open(sys.argv[1]))
    out = sys.argv[2]
    segments = [(float(a), float(b)) for a, b, *_ in spec["segments"]]
    accent = hex_rgb(spec.get("accent", "#F47B20"))
    ctx = spec.get("context", {})
    blur = spec.get("bottom", {}).get("blur", True)
    work = tempfile.mkdtemp(prefix="banger_")

    overlays = []  # (png, x, y, start or None, end or None)

    # Static layer: header and tile tags, one full-canvas PNG.
    static = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    y = 120
    if ctx.get("kicker"):
        p = os.path.join(work, "kicker.png")
        w, h = pill_png(p, [(ctx["kicker"], (255, 255, 255))], font(36, spec), (20, 20, 20, 230))
        static.alpha_composite(Image.open(p), ((W - w) // 2, y))
        y += h + 10
    if ctx.get("headline"):
        f = font(50, spec)
        for i, line in enumerate(balanced(ctx["headline"].split(), f, W - 120)):
            p = os.path.join(work, f"headline{i}.png")
            w, h = pill_png(p, [(" ".join(line), (0, 0, 0))], f, (255, 255, 255, 255))
            static.alpha_composite(Image.open(p), ((W - w) // 2, y))
            y += h + 6
    tag_f = font(30, spec)
    top_tag_y = max(HEADER + 20, y + 16)
    for key, ty in (("top_tag", top_tag_y), ("bottom_tag", SEAM + 20)):
        if ctx.get(key):
            p = os.path.join(work, f"{key}.png")
            pill_png(p, [(ctx[key], (255, 255, 255))], tag_f, (0, 0, 0, 200), pad=(16, 8), radius=10)
            static.alpha_composite(Image.open(p), (30, ty))
    static_png = os.path.join(work, "static.png")
    static.save(static_png)
    overlays.append((static_png, 0, 0, None, None))

    # Captions: white on black pills, the spoken word in the accent color.
    words, total = to_reel_clock(load_words(spec), segments)
    cap_f = font(52, spec)
    n = 0
    for line in caption_lines(words):
        rows = wrap([w[2] for w in line], cap_f, W - 160)
        for i, w in enumerate(line):
            start = w[0]
            end = line[i + 1][0] if i + 1 < len(line) else w[1] + 0.25
            imgs, k = [], 0
            for row in rows:
                runs = []
                for j, t in enumerate(row):
                    runs.append(((" " if j else "") + t, accent if k == i else (255, 255, 255)))
                    k += 1
                p = os.path.join(work, f"cap{n}_{len(imgs)}.png")
                imgs.append((p,) + pill_png(p, runs, cap_f, (0, 0, 0, 235)))
            base_y = SEAM - 30 - sum(h + 6 for _, _, h in imgs)
            for p, pw, ph in imgs:
                overlays.append((p, (W - pw) // 2, base_y, start, end))
                base_y += ph + 6
            n += 1

    # Stickers: white box, black bold text, held about 3 seconds.
    st_f = font(44, spec)
    for i, s in enumerate(spec.get("stickers", [])):
        p = os.path.join(work, f"sticker{i}.png")
        pw, ph = pill_png(p, [(s["text"], (0, 0, 0))], st_f, (255, 255, 255, 255), pad=(26, 16), radius=18)
        img = Image.open(p).rotate(-3 if i % 2 else 3, expand=True, resample=Image.BICUBIC)
        img.save(p)
        sy = top_tag_y + 80 if s.get("zone", "top") == "top" else SEAM + 100
        overlays.append((p, (W - img.width) // 2, sy, float(s["start"]), float(s["end"])))

    # Filter graph.
    def crop(c):
        w, h, x, yy = c.split(":")
        return f"crop={w}:{h}:{x}:{yy}"

    g = []
    for i, (a, b) in enumerate(segments):
        g.append(f"[0:v]trim=start={a}:end={b},setpts=PTS-STARTPTS,fps={FPS}[v{i}]")
        g.append(f"[0:a]atrim=start={a}:end={b},asetpts=PTS-STARTPTS[a{i}]")
    pairs = "".join(f"[v{i}][a{i}]" for i in range(len(segments)))
    g.append(f"{pairs}concat=n={len(segments)}:v=1:a=1[cv][ca]")
    g.append("[cv]split=2[s1][s2]")
    fill = f"scale={W}:{TILE}:force_original_aspect_ratio=increase,crop={W}:{TILE},setsar=1"
    g.append(f"[s1]{crop(spec['top']['crop'])},{fill}[top]")
    blur_f = ",boxblur=luma_radius=45:luma_power=4:chroma_radius=20:chroma_power=2" if blur else ""
    g.append(f"[s2]{crop(spec['bottom']['crop'])},{fill}{blur_f}[bot]")
    g.append(f"color=c=black:s={W}x{H}:r={FPS}:d={total:.3f}[bg]")
    g.append(f"[bg][top]overlay=0:{HEADER}:shortest=1[b1]")
    g.append(f"[b1][bot]overlay=0:{SEAM}[b2]")
    last = "b2"
    for i, (png, x, yy, s, e) in enumerate(overlays):
        en = f":enable='between(t,{s:.3f},{e:.3f})'" if s is not None else ""
        nxt = f"o{i}"
        g.append(f"[{last}][{i + 1}:v]overlay={x}:{yy}{en}[{nxt}]")
        last = nxt
    graph = os.path.join(work, "graph.txt")
    open(graph, "w").write(";\n".join(g))

    cmd = ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", spec["source"]]
    for png, *_ in overlays:
        cmd += ["-i", png]
    ver = subprocess.run(["ffmpeg", "-version"], capture_output=True, text=True).stdout
    m = re.search(r"ffmpeg version n?(\d+)\.(\d+)", ver)
    new = m and (int(m.group(1)), int(m.group(2))) >= (7, 1)
    cmd += (["-/filter_complex", graph] if new else ["-filter_complex_script", graph])
    cmd += ["-map", f"[{last}]", "-map", "[ca]", "-c:v", "libx264", "-preset", "medium", "-crf", "20",
            "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", out]
    subprocess.run(cmd, check=True)
    print(f"rendered {out} ({total:.1f}s, {len(words)} captioned words, client blur {'on' if blur else 'OFF'})")


if __name__ == "__main__":
    main()
