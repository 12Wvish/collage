"""
Video Optimizer (local, Windows)
================================
Input : one raw video file
Output: output/ folder containing
    - part1.mp4 / part2.mp4          (split video)
    - part1_final.mp4 / part2_final  (with hook text burned in first seconds)
    - thumbnail_part1.jpg / _part2   (YouTube-style thumbnails)
    - part1_metadata.txt / part2     (titles, hooks, descriptions, hashtags)
    - all_metadata.json

Engines:
    --engine quick   : keyword heuristics only (fast, works fully offline, no AI model)
    --engine ai      : FLAN-T5 local model (better titles, slower first run)
"""

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import textwrap
from pathlib import Path

os.environ.setdefault("HF_HUB_DISABLE_SYMLINKS_WARNING", "1")

# ── Add NVIDIA CUDA DLL folders to PATH so faster-whisper GPU mode works
# on Windows without a full CUDA Toolkit install.
def _add_nvidia_dll_dirs():
    import site
    for sp in site.getsitepackages():
        nvidia = Path(sp) / "nvidia"
        if nvidia.exists():
            for sub in nvidia.iterdir():
                bin_dir = sub / "bin"
                if bin_dir.exists():
                    os.add_dll_directory(str(bin_dir))
                    old = os.environ.get("PATH", "")
                    if str(bin_dir) not in old:
                        os.environ["PATH"] = old + os.pathsep + str(bin_dir)
_add_nvidia_dll_dirs()

# ---------------------------------------------------------------- utilities

def find_ffmpeg():
    """Locate ffmpeg: env var -> PATH -> imageio-ffmpeg bundled binary."""
    env = os.environ.get("FFMPEG_PATH")
    if env and Path(env).exists():
        return env
    if shutil.which("ffmpeg"):
        return "ffmpeg"
    try:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except Exception:
        return None


def run(cmd, **kw):
    """Run a subprocess command, raising with output on failure."""
    proc = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8",
                          errors="replace", **kw)
    if proc.returncode != 0:
        raise RuntimeError(
            f"Command failed ({proc.returncode}): {' '.join(map(str, cmd))}\n"
            f"{proc.stderr[-2000:]}"
        )
    return proc


def probe_duration(ffmpeg, video_path):
    """Read 'Duration: HH:MM:SS.ms' from ffmpeg's stderr."""
    proc = subprocess.run([ffmpeg, "-i", str(video_path)],
                          capture_output=True, text=True, encoding="utf-8",
                          errors="replace")
    info = proc.stderr
    m = re.search(r"Duration:\s*(\d+):(\d+):(\d+(?:\.\d+)?)", info)
    if not m:
        raise RuntimeError(f"Could not read duration of {video_path}")
    h, mnt, s = int(m.group(1)), int(m.group(2)), float(m.group(3))
    return h * 3600 + mnt * 60 + s


def find_bold_font():
    candidates = [
        r"C:\Windows\Fonts\arialbd.ttf",   # Arial Bold
        r"C:\Windows\Fonts\impact.ttf",
        r"C:\Windows\Fonts\arial.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    ]
    for c in candidates:
        if Path(c).exists():
            return c
    return None


# ---------------------------------------------------------------- split

def split_video(ffmpeg, video, workdir, split_ratio):
    dur = probe_duration(ffmpeg, video)
    split_at = dur * split_ratio
    p1 = workdir / "part1.mp4"
    p2 = workdir / "part2.mp4"
    print(f"[i] Duration {dur:.1f}s -> split at {split_at:.1f}s "
          f"(P1 {split_at:.0f}s / P2 {dur - split_at:.0f}s)")

    print("[i] Encoding part 1 ...")
    run([ffmpeg, "-y", "-i", str(video), "-t", f"{split_at:.3f}",
         "-c:v", "libx264", "-crf", "23", "-preset", "veryfast",
         "-c:a", "aac", "-movflags", "+faststart", str(p1), "-loglevel", "error"])
    print("[i] Encoding part 2 ...")
    run([ffmpeg, "-y", "-ss", f"{split_at:.3f}", "-i", str(video),
         "-c:v", "libx264", "-crf", "23", "-preset", "veryfast",
         "-c:a", "aac", "-movflags", "+faststart", str(p2), "-loglevel", "error"])
    return p1, p2, split_at, dur


# ---------------------------------------------------------------- transcription

def transcribe(part_path, model_name="small", ffmpeg=None, use_gpu=False):
    """Transcribe a media file. Audio is decoded with ffmpeg (not PyAV,
    whose Windows/Python 3.13 wheels are incompatible with faster-whisper)
    and passed to Whisper as raw float32 samples at 16 kHz mono."""
    import wave
    import numpy as np
    from faster_whisper import WhisperModel

    ffmpeg = ffmpeg or find_ffmpeg()
    wav = Path(str(part_path) + ".16k.wav")
    run([ffmpeg, "-y", "-i", str(part_path), "-vn", "-acodec", "pcm_s16le",
         "-ar", "16000", "-ac", "1", str(wav), "-loglevel", "error"])

    with wave.open(str(wav), "rb") as w:
        assert w.getframerate() == 16000 and w.getnchannels() == 1
        pcm = w.readframes(w.getnframes())
    audio = np.frombuffer(pcm, dtype=np.int16).astype(np.float32) / 32768.0
    wav.unlink(missing_ok=True)

    if use_gpu:
        try:
            model = WhisperModel(model_name, device="cuda", compute_type="float16")
            print(f"[i] Whisper on GPU ({model_name})")
        except Exception as e:
            print(f"[i] GPU unavailable ({e.__class__.__name__}) -> CPU")
            model = WhisperModel(model_name, device="cpu", compute_type="int8")
            print(f"[i] Whisper on CPU ({model_name})")
    else:
        model = WhisperModel(model_name, device="cpu", compute_type="int8")
        print(f"[i] Whisper on CPU ({model_name})")

    segments, info = model.transcribe(audio)
    text = " ".join(s.text.strip() for s in segments).strip()
    return text, info.language


# ---------------------------------------------------------------- metadata: quick engine

STOPWORDS = set("""a an the and or but if while of to in on for with at by from up about
into over after is are was were be been being this that these those it its i you he she
they we do does did not no so very can will just have has had""".split())

VIRAL_PATTERNS = [
    "You Won't Believe What Happens Next",
    "This Will Change Everything",
    "The Truth Nobody Tells You",
    "Watch This Before It's Too Late",
    "The Moment Everything Changed",
]

HOOK_PATTERNS = [
    "Wait for the end... it will shock you",
    "Nobody expected what happens next",
    "This is the part everyone missed",
    "Do not skip the first 10 seconds",
]


def keywords_from(text, top=8):
    words = re.findall(r"[A-Za-z\u0900-\u097F]{3,}", text.lower())
    words = [w for w in words if w not in STOPWORDS]
    counts = {}
    for w in words:
        counts[w] = counts.get(w, 0) + 1
    ranked = sorted(counts, key=counts.get, reverse=True)
    return ranked[:top]


def quick_metadata(transcript, part_num, duration):
    kws = keywords_from(transcript)
    topic = " ".join(kws[:3]).title() if kws else "This Story"
    kw_tags = " ".join("#" + k.replace(" ", "") for k in kws[:6])

    title = f"{topic} - Part {part_num} | {VIRAL_PATTERNS[part_num % len(VIRAL_PATTERNS)]}"
    if len(title) > 95:
        title = title[:92] + "..."

    return {
        "part": part_num,
        "duration": f"{duration:.1f}s",
        "title": title,
        "hook": HOOK_PATTERNS[part_num % len(HOOK_PATTERNS)],
        "description": (
            f"{topic} - Part {part_num}. Watch the full story and see how it unfolds. "
            f"If you enjoyed it, like the video, subscribe, and comment your favorite moment. "
            f"Part {3 - part_num} is coming next - stay tuned!"
        ),
        "hashtags": f"#viral #trending #story #mustwatch #part{part_num} {kw_tags}",
        "thumb_text": " ".join(k.title() for k in kws[:3] or ["WATCH", "THIS"]).upper(),
        "tags": ", ".join(kws),
        "transcript": transcript,
    }


# ---------------------------------------------------------------- metadata: AI engine

_AI_MODEL = None

def ai_metadata(transcript, part_num, duration):
    global _AI_MODEL
    from transformers import pipeline

    if _AI_MODEL is None:
        print("[i] Loading FLAN-T5-base (first run downloads ~1 GB) ...")
        _AI_MODEL = pipeline("text2text-generation", model="google/flan-t5-base")

    t = transcript[:700]
    if not t.strip():
        t = "an emotional storytelling video"

    def ask(prompt, max_new=64):
        out = _AI_MODEL(prompt, max_new_tokens=max_new, do_sample=True,
                        temperature=0.85)[0]["generated_text"].strip()
        return out

    title = ask(
        f"Write one short viral YouTube title under 70 characters, "
        f"curiosity driven, no quotes. Video: {t} Title:")
    hook = ask(
        f"Write one scroll-stopping hook sentence under 15 words for the "
        f"start of a video. Video: {t} Hook:")
    desc = ask(
        f"Write an engaging 3 sentence YouTube description with a call to "
        f"action. Video: {t} Description:", max_new=110)
    hashtags_raw = ask(
        f"Generate 12 relevant hashtags starting with # separated by spaces. "
        f"Video: {t} Hashtags:", max_new=80)
    hashtags = " ".join(w if w.startswith("#") else "#" + w.strip(",.")
                        for w in hashtags_raw.split() if len(w) > 1)
    thumb = ask(
        f"Write 3 to 5 ALL CAPS bold words for a YouTube thumbnail. "
        f"Video: {t} Thumbnail text:")
    tags = ask(f"List 10 comma separated search tags. Video: {t} Tags:", max_new=60)

    return {
        "part": part_num,
        "duration": f"{duration:.1f}s",
        "title": title,
        "hook": hook,
        "description": desc,
        "hashtags": hashtags,
        "thumb_text": thumb.upper(),
        "tags": tags,
        "transcript": transcript,
    }


# ---------------------------------------------------------------- thumbnail

def make_thumbnail(ffmpeg, video_path, thumb_text, part_num, out_path):
    from PIL import Image, ImageDraw, ImageEnhance, ImageFont

    frame = out_path.parent / f"_frame_{part_num}.png"
    # extract a frame at 25% of duration
    dur = probe_duration(ffmpeg, video_path)
    ts = dur * 0.25
    run([ffmpeg, "-y", "-ss", f"{ts:.2f}", "-i", str(video_path),
         "-frames:v", "1", str(frame), "-loglevel", "error"])

    img = Image.open(frame).convert("RGB")
    img = img.resize((1280, 720))
    img = ImageEnhance.Contrast(img).enhance(1.25)
    img = ImageEnhance.Color(img).enhance(1.35)

    draw = ImageDraw.Draw(img, "RGBA")
    W, H = img.size

    font_path = find_bold_font()
    f_big = ImageFont.truetype(font_path, 88) if font_path else ImageFont.load_default()
    f_mid = ImageFont.truetype(font_path, 40) if font_path else ImageFont.load_default()
    f_bad = ImageFont.truetype(font_path, 44) if font_path else ImageFont.load_default()

    # bottom gradient
    for y in range(H // 2, H):
        a = int(165 * (y - H // 2) / (H // 2))
        draw.line([(0, y), (W, y)], fill=(0, 0, 0, a))

    def outlined(text, xy, font, fill):
        x, y = xy
        draw.text((x + 4, y + 4), text, font=font, fill=(0, 0, 0, 220))
        draw.text((x, y), text, font=font, fill=fill)

    # part badge
    draw.rectangle([20, 20, 200, 86], fill=(230, 20, 20))
    draw.text((40, 30), f"PART {part_num}", font=f_bad, fill="white")

    # big words
    words = (thumb_text or "WATCH THIS").split()
    lines = [" ".join(words[i:i + 3]) for i in range(0, len(words), 3)][:3]
    y = H // 4
    for line in lines:
        bbox = draw.textbbox((0, 0), line, font=f_big)
        tw = bbox[2] - bbox[0]
        outlined(line, ((W - tw) // 2, y), f_big, (255, 225, 0))
        y += 100

    img.save(out_path, quality=95)
    frame.unlink(missing_ok=True)
    return out_path


# ---------------------------------------------------------------- hook overlay

def add_hook_overlay(ffmpeg, video_path, hook_text, out_path, seconds=4.0):
    font = find_bold_font()
    if not font or not hook_text:
        shutil.copy(video_path, out_path)
        return out_path

    wrapped = textwrap.fill(hook_text, 40)
    # escape for the ffmpeg filter parser: drop apostrophes (they break the
    # single-quoted text field), escape colons, normalise path separators
    esc = (wrapped.replace("'", "").replace("\\", "\\\\")
           .replace(":", "\\:").replace(",", "\\,"))
    font_esc = font.replace("\\", "/").replace(":", "\\:")
    vf = (
        f"drawtext=fontfile='{font_esc}':text='{esc}':"
        f"fontcolor=white:fontsize=44:borderw=3:bordercolor=black:"
        f"x=(w-text_w)/2:y=h/5:enable='between(t,0,{seconds})'"
    )
    run([ffmpeg, "-y", "-i", str(video_path), "-vf", vf,
         "-c:v", "libx264", "-crf", "23", "-preset", "veryfast",
         "-c:a", "copy", str(out_path), "-loglevel", "error"])
    return out_path


# ---------------------------------------------------------------- report

def save_report(meta, path):
    with open(path, "w", encoding="utf-8") as f:
        f.write(f"===== PART {meta['part']} - VIDEO OPTIMIZER REPORT =====\n\n")
        f.write(f"DURATION : {meta['duration']}\n\n")
        f.write(f"TITLE\n{meta['title']}\n\n")
        f.write(f"HOOK (first seconds on screen)\n{meta['hook']}\n\n")
        f.write(f"THUMBNAIL TEXT\n{meta['thumb_text']}\n\n")
        f.write(f"DESCRIPTION\n{meta['description']}\n\n")
        f.write(f"HASHTAGS\n{meta['hashtags']}\n\n")
        f.write(f"TAGS\n{meta['tags']}\n\n")
        f.write(f"TRANSCRIPT\n{meta['transcript']}\n")


def print_report(meta):
    bar = "=" * 64
    print(f"\n{bar}\n  PART {meta['part']}  ({meta['duration']})\n{bar}")
    print(f"\n TITLE      : {meta['title']}")
    print(f" Hook       : {meta['hook']}")
    print(f" Thumb text : {meta['thumb_text']}")
    print(f" Description: {meta['description'][:160]}")
    print(f" Hashtags   : {meta['hashtags']}")
    print(f" Tags       : {meta['tags']}\n")


# ---------------------------------------------------------------- main

def main():
    ap = argparse.ArgumentParser(description="Local video optimizer")
    ap.add_argument("video", help="path to the input video")
    ap.add_argument("--ratio", type=float, default=0.5,
                    help="split point, 0.5 = equal halves")
    ap.add_argument("--engine", choices=["quick", "ai"], default="quick",
                    help="metadata engine: quick (heuristics) or ai (FLAN-T5)")
    ap.add_argument("--whisper", default="small",
                    help="whisper model size: tiny/base/small/medium")
    ap.add_argument("--gpu", action="store_true",
                    help="try GPU for Whisper (needs CUDA torch + cuBLAS DLLs)")
    ap.add_argument("--outdir", default=None, help="output directory")
    args = ap.parse_args()

    video = Path(args.video).expanduser().resolve()
    if not video.exists():
        sys.exit(f"[x] File not found: {video}")

    ffmpeg = find_ffmpeg()
    if not ffmpeg:
        sys.exit("[x] ffmpeg not found. Install imageio-ffmpeg (in requirements.txt) "
                 "or set FFMPEG_PATH.")

    outdir = Path(args.outdir).resolve() if args.outdir else Path.cwd() / "output"
    outdir.mkdir(parents=True, exist_ok=True)

    # safe local copy with ascii name (Hindi/emoji filenames break tools)
    safe = outdir / "_input.mp4"
    shutil.copy(video, safe)

    p1, p2, split_at, dur = split_video(ffmpeg, safe, outdir, args.ratio)

    results = []
    for num, part in [(1, p1), (2, p2)]:
        part_dur = split_at if num == 1 else dur - split_at

        print(f"\n[i] Transcribing part {num} ...")
        transcript, lang = transcribe(part, args.whisper, ffmpeg, use_gpu=args.gpu)
        print(f"[i] Language: {lang}, {len(transcript)} chars")

        if args.engine == "ai":
            meta = ai_metadata(transcript, num, part_dur)
        else:
            meta = quick_metadata(transcript, num, part_dur)

        thumb = make_thumbnail(ffmpeg, part, meta["thumb_text"], num,
                               outdir / f"thumbnail_part{num}.jpg")
        final = add_hook_overlay(ffmpeg, part, meta["hook"],
                                 outdir / f"part{num}_final.mp4")
        meta["thumbnail"] = str(thumb)
        meta["video"] = str(final)
        results.append(meta)
        print_report(meta)

        save_report(meta, outdir / f"part{num}_metadata.txt")

    with open(outdir / "all_metadata.json", "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2, ensure_ascii=False)

    safe.unlink(missing_ok=True)

    print(f"\n[+] DONE. Everything is in: {outdir}")
    for r in results:
        print(f"    part {r['part']}: {r['video']}  |  thumb: {r['thumbnail']}")


if __name__ == "__main__":
    main()
