"""
Script + Images → Video
========================
Give a text script and a folder of images.
Outputs a final MP4 exactly like the video-optimizer output:
  - each image shown for the duration of its matching narration
  - Ken Burns zoom effect on each image
  - subtitles burned in (bottom center)
  - hook text on the first few seconds
  - smooth crossfade between scenes
  - optional background music

Usage:
    py -3.12 make_video.py --script script.txt --images images/ --voice sample.wav
    py -3.12 make_video.py --script script.txt --images images/ --tts  (built-in voice, no sample needed)

Script format (script.txt):
    Each line = one scene. The script will be matched to images in order.
    Example:
        भगवान की मर्जी के बिना पत्ता नहीं हिलता।
        लेकिन पापों का जिम्मेदार कौन है?
        सदन कसाई की अद्भुत कथा सुनिए।

Image folder:
    Put images named 1.jpg 2.jpg 3.jpg ... (or any name, sorted alphabetically)
    One image per script line. If fewer images than lines, images are reused.
"""

import argparse, os, sys, shutil, re, json, textwrap, warnings
from pathlib import Path

warnings.filterwarnings("ignore")
os.environ.setdefault("HF_HUB_DISABLE_SYMLINKS_WARNING", "1")

# ── Add NVIDIA CUDA DLL dirs (needed for GPU Whisper / TTS on Windows)
def _add_nvidia_dll_dirs():
    import site
    for sp in site.getsitepackages():
        nvidia = Path(sp) / "nvidia"
        if nvidia.exists():
            for sub in nvidia.iterdir():
                bin_dir = sub / "bin"
                if bin_dir.exists():
                    try:
                        os.add_dll_directory(str(bin_dir))
                    except Exception:
                        pass
                    old = os.environ.get("PATH", "")
                    if str(bin_dir) not in old:
                        os.environ["PATH"] = old + os.pathsep + str(bin_dir)
_add_nvidia_dll_dirs()


# ──────────────────────────────────────────────
# helpers
# ──────────────────────────────────────────────

def find_ffmpeg():
    import imageio_ffmpeg
    return imageio_ffmpeg.get_ffmpeg_exe()


def run(cmd):
    import subprocess
    p = subprocess.run(cmd, capture_output=True, text=True,
                       encoding="utf-8", errors="replace")
    if p.returncode != 0:
        raise RuntimeError(f"ffmpeg error:\n{p.stderr[-1500:]}")
    return p


def find_bold_font():
    candidates = [
        r"C:\Windows\Fonts\impact.ttf",
        r"C:\Windows\Fonts\arialbd.ttf",
        r"C:\Windows\Fonts\arial.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    ]
    for c in candidates:
        if Path(c).exists():
            return c
    return None


def load_images(images_dir):
    exts = {".jpg", ".jpeg", ".png", ".webp", ".bmp"}
    imgs = sorted(
        [p for p in Path(images_dir).iterdir() if p.suffix.lower() in exts]
    )
    if not imgs:
        sys.exit(f"[x] No images found in {images_dir}")
    return imgs


def parse_script(script_path):
    lines = Path(script_path).read_text(encoding="utf-8").strip().splitlines()
    # remove blank lines and comment lines
    lines = [l.strip() for l in lines if l.strip() and not l.startswith("#")]
    if not lines:
        sys.exit(f"[x] Script file is empty: {script_path}")
    return lines


# ──────────────────────────────────────────────
# voice generation
# ──────────────────────────────────────────────

def generate_tts_coqui(lines, voice_sample, outdir, language="hi"):
    """Clone voice using XTTS-v2 (needs TTS package)."""
    try:
        from TTS.api import TTS as CoquiTTS
        import torch
    except ImportError:
        sys.exit("[x] TTS not installed. Run: py -3.12 -m pip install TTS")

    device = "cuda" if torch.cuda.is_available() else "cpu"
    print(f"[i] Loading XTTS-v2 on {device} ...")
    model = CoquiTTS("tts_models/multilingual/multi-dataset/xtts_v2").to(device)

    audio_paths = []
    for i, line in enumerate(lines):
        out = outdir / f"line_{i:03d}.wav"
        if out.exists():
            print(f"[i] Line {i+1}/{len(lines)} (cached)")
        else:
            print(f"[i] Line {i+1}/{len(lines)}: {line[:60]}")
            model.tts_to_file(
                text=line,
                speaker_wav=str(voice_sample),
                language=language,
                file_path=str(out)
            )
        audio_paths.append(out)
    return audio_paths


def generate_tts_pyttsx3(lines, outdir):
    """Built-in Windows TTS (no internet, no model download)."""
    try:
        import pyttsx3, wave, struct
    except ImportError:
        sys.exit("[x] pyttsx3 not installed. Run: py -3.12 -m pip install pyttsx3")

    engine = pyttsx3.init()
    engine.setProperty("rate", 150)
    audio_paths = []
    for i, line in enumerate(lines):
        out = outdir / f"line_{i:03d}.wav"
        if not out.exists():
            print(f"[i] TTS line {i+1}/{len(lines)}: {line[:60]}")
            engine.save_to_file(line, str(out))
            engine.runAndWait()
        audio_paths.append(out)
    return audio_paths


def get_audio_duration(path):
    import wave
    try:
        with wave.open(str(path), "rb") as w:
            return w.getnframes() / w.getframerate()
    except Exception:
        # fallback: ffprobe
        import subprocess, json as j
        ff = find_ffmpeg().replace("ffmpeg", "ffprobe").replace(
            "ffmpeg.exe", "ffprobe.exe"
        )
        if not Path(ff).exists():
            ff = "ffprobe"
        r = subprocess.run(
            [ff, "-v", "quiet", "-print_format", "json",
             "-show_streams", str(path)],
            capture_output=True, text=True
        )
        data = j.loads(r.stdout)
        return float(data["streams"][0].get("duration", 3))


# ──────────────────────────────────────────────
# video assembly
# ──────────────────────────────────────────────

def make_scene_clip(ffmpeg, image_path, audio_path, duration,
                    subtitle_text, scene_idx, tmpdir,
                    width=1280, height=720,
                    zoom_in=True, font=None,
                    add_subtitles=True):
    """
    Build one scene: image + zoom effect + subtitle + audio → temp mp4.
    """
    out = tmpdir / f"scene_{scene_idx:03d}.mp4"
    if out.exists():
        return out

    # 1. scale + pad image to exact resolution
    img_padded = tmpdir / f"img_{scene_idx:03d}.png"
    run([ffmpeg, "-y", "-i", str(image_path),
         "-vf", f"scale={width}:{height}:force_original_aspect_ratio=decrease,"
                f"pad={width}:{height}:(ow-iw)/2:(oh-ih)/2:color=black",
         str(img_padded), "-loglevel", "error"])

    # 2. build video filter: zoom + subtitle
    # Ken Burns: gentle 1.0 → 1.04 zoom over the duration
    total_frames = int(duration * 25)  # 25 fps
    if zoom_in:
        zoom_expr = f"'1+0.04*on/{total_frames}'"
        x_expr    = "iw/2-(iw/zoom/2)"
        y_expr    = "ih/2-(ih/zoom/2)"
    else:
        zoom_expr = f"'1.04-0.04*on/{total_frames}'"
        x_expr    = "iw/2-(iw/zoom/2)"
        y_expr    = "ih/2-(ih/zoom/2)"

    vf_parts = [
        f"zoompan=z={zoom_expr}:x={x_expr}:y={y_expr}"
        f":d={total_frames}:s={width}x{height}:fps=25"
    ]

    # subtitle drawtext
    if add_subtitles and subtitle_text and font:
        wrapped   = textwrap.fill(subtitle_text, width=55)
        lines_txt = wrapped.replace("\n", "\n")  # keep newlines
        # escape for drawtext: colons, backslashes, single quotes
        esc = (lines_txt
               .replace("\\", "\\\\")
               .replace(":", "\\:")
               .replace("'", "")
               .replace(",", "\\,"))
        font_esc = font.replace("\\", "/").replace(":", "\\:")
        # multi-line via \n replacement — drawtext uses \n for newlines
        esc = esc.replace("\n", "\\n")
        sub_filter = (
            f"drawtext=fontfile='{font_esc}':text='{esc}':"
            f"fontcolor=white:fontsize=36:"
            f"borderw=2:bordercolor=black:"
            f"x=(w-text_w)/2:y=h-100:"
            f"line_spacing=8"
        )
        vf_parts.append(sub_filter)

    vf = ",".join(vf_parts)

    # 3. render scene video (silent)
    silent_vid = tmpdir / f"silent_{scene_idx:03d}.mp4"
    run([ffmpeg, "-y",
         "-loop", "1", "-t", f"{duration:.3f}", "-i", str(img_padded),
         "-vf", vf,
         "-c:v", "libx264", "-preset", "veryfast", "-crf", "22",
         "-pix_fmt", "yuv420p", "-r", "25",
         str(silent_vid), "-loglevel", "error"])

    # 4. mux audio into scene
    run([ffmpeg, "-y",
         "-i", str(silent_vid), "-i", str(audio_path),
         "-c:v", "copy", "-c:a", "aac",
         "-shortest", str(out), "-loglevel", "error"])

    img_padded.unlink(missing_ok=True)
    silent_vid.unlink(missing_ok=True)
    return out


def add_hook_overlay(ffmpeg, video_path, hook_text, out_path,
                     seconds=4.0, font=None):
    """Burns hook text onto first N seconds (same as optimizer)."""
    if not font or not hook_text:
        shutil.copy(video_path, out_path)
        return out_path

    wrapped  = textwrap.fill(hook_text, 38)
    esc      = (wrapped.replace("\\", "\\\\")
                       .replace(":", "\\:")
                       .replace("'", "")
                       .replace(",", "\\,")
                       .replace("\n", "\\n"))
    font_esc = font.replace("\\", "/").replace(":", "\\:")

    vf = (
        f"drawtext=fontfile='{font_esc}':text='{esc}':"
        f"fontcolor=yellow:fontsize=52:"
        f"borderw=3:bordercolor=black:"
        f"x=(w-text_w)/2:y=h/5:"
        f"enable='between(t,0,{seconds})'"
    )
    run([ffmpeg, "-y", "-i", str(video_path), "-vf", vf,
         "-c:v", "libx264", "-preset", "veryfast", "-crf", "22",
         "-c:a", "copy", str(out_path), "-loglevel", "error"])
    return out_path


def concat_clips(ffmpeg, clip_paths, outdir):
    """Concatenate all scene clips into final video."""
    list_file = outdir / "concat_list.txt"
    with open(list_file, "w", encoding="utf-8") as f:
        for p in clip_paths:
            f.write(f"file '{str(p).replace(chr(92), '/')}'\n")
    out = outdir / "final_raw.mp4"
    run([ffmpeg, "-y", "-f", "concat", "-safe", "0",
         "-i", str(list_file),
         "-c:v", "libx264", "-preset", "veryfast", "-crf", "22",
         "-c:a", "aac", str(out), "-loglevel", "error"])
    list_file.unlink(missing_ok=True)
    return out


def make_thumbnail(ffmpeg, image_path, title, thumb_text, outpath):
    from PIL import Image, ImageDraw, ImageEnhance, ImageFont
    img = Image.open(image_path).convert("RGB")
    img = img.resize((1280, 720))
    img = ImageEnhance.Contrast(img).enhance(1.25)
    img = ImageEnhance.Color(img).enhance(1.35)

    draw  = ImageDraw.Draw(img, "RGBA")
    W, H  = img.size
    fp    = find_bold_font()
    f_big = ImageFont.truetype(fp, 90) if fp else ImageFont.load_default()
    f_mid = ImageFont.truetype(fp, 38) if fp else ImageFont.load_default()
    f_bad = ImageFont.truetype(fp, 44) if fp else ImageFont.load_default()

    # gradient
    for y in range(H // 2, H):
        a = int(165 * (y - H // 2) / (H // 2))
        draw.line([(0, y), (W, y)], fill=(0, 0, 0, a))

    def outlined(text, xy, font, fill):
        x, y = xy
        draw.text((x+4, y+4), text, font=font, fill=(0,0,0,200))
        draw.text((x, y), text, font=font, fill=fill)

    # thumb big text
    words = (thumb_text or "WATCH").split()[:6]
    lines = [" ".join(words[i:i+3]) for i in range(0, len(words), 3)]
    y = H // 5
    for line in lines[:3]:
        bb = draw.textbbox((0,0), line, font=f_big)
        tw = bb[2] - bb[0]
        outlined(line, ((W-tw)//2, y), f_big, (255, 225, 0))
        y += 100

    # title at bottom
    wrapped_title = textwrap.fill(title, 50)
    y = H - 160
    for line in wrapped_title.split("\n")[:2]:
        bb = draw.textbbox((0,0), line, font=f_mid)
        tw = bb[2] - bb[0]
        outlined(line, ((W-tw)//2, y), f_mid, (255,255,255))
        y += 50

    img.convert("RGB").save(outpath, quality=95)
    return outpath


# ──────────────────────────────────────────────
# main
# ──────────────────────────────────────────────

def main():
    ap = argparse.ArgumentParser(
        description="Script + Images → Video (same style as video-optimizer output)"
    )
    ap.add_argument("--script",   required=True,
                    help="Path to script .txt file (one line = one scene)")
    ap.add_argument("--images",   required=True,
                    help="Folder containing scene images (sorted order)")
    ap.add_argument("--voice",    default=None,
                    help="Voice sample WAV/MP4 for XTTS-v2 cloning")
    ap.add_argument("--tts",      action="store_true",
                    help="Use built-in Windows TTS (no voice sample needed)")
    ap.add_argument("--language", default="hi",
                    help="Language code for XTTS-v2: hi en es fr etc. (default: hi)")
    ap.add_argument("--hook",     default="",
                    help="Hook text shown in first 4 seconds (optional)")
    ap.add_argument("--title",    default="My Video",
                    help="Title for thumbnail")
    ap.add_argument("--thumb-text", default="",
                    help="Big bold text on thumbnail (optional)")
    ap.add_argument("--music",    default=None,
                    help="Background music WAV/MP3 (optional, mixed at low volume)")
    ap.add_argument("--width",    type=int, default=1280)
    ap.add_argument("--height",   type=int, default=720)
    ap.add_argument("--outdir",   default="output")
    ap.add_argument("--no-subs",  action="store_true",
                    help="Disable subtitle overlay")
    args = ap.parse_args()

    ffmpeg  = find_ffmpeg()
    font    = find_bold_font()
    outdir  = Path(args.outdir)
    tmpdir  = outdir / "_tmp"
    audiodir= outdir / "_audio"
    outdir.mkdir(parents=True, exist_ok=True)
    tmpdir.mkdir(exist_ok=True)
    audiodir.mkdir(exist_ok=True)

    # ── load inputs
    lines  = parse_script(args.script)
    images = load_images(args.images)
    print(f"[i] Script lines : {len(lines)}")
    print(f"[i] Images found : {len(images)}")

    # match images to lines (cycle if fewer images)
    matched_images = [images[i % len(images)] for i in range(len(lines))]

    # ── generate audio
    if args.tts:
        print("\n[i] Using built-in Windows TTS ...")
        audio_paths = generate_tts_pyttsx3(lines, audiodir)
    elif args.voice:
        # check if voice is a video — extract audio first
        voice_path = Path(args.voice)
        if voice_path.suffix.lower() in {".mp4", ".mov", ".avi", ".mkv"}:
            print("[i] Extracting audio from voice video ...")
            voice_wav = audiodir / "voice_sample.wav"
            run([ffmpeg, "-y", "-i", str(voice_path),
                 "-vn", "-acodec", "pcm_s16le", "-ar", "22050", "-ac", "1",
                 str(voice_wav), "-loglevel", "error"])
            voice_path = voice_wav
        print("\n[i] Cloning voice with XTTS-v2 ...")
        audio_paths = generate_tts_coqui(
            lines, voice_path, audiodir, language=args.language
        )
    else:
        sys.exit("[x] Provide --voice <sample> or --tts")

    # get durations
    durations = [get_audio_duration(p) + 0.3 for p in audio_paths]
    total_dur = sum(durations)
    print(f"\n[i] Total video length: {total_dur:.1f}s ({total_dur/60:.1f} min)")

    # ── build scene clips
    print("\n[i] Building scene clips ...")
    scene_clips = []
    for i, (line, img, audio, dur) in enumerate(
            zip(lines, matched_images, audio_paths, durations)):
        print(f"  Scene {i+1}/{len(lines)}: {line[:55]}...")
        clip = make_scene_clip(
            ffmpeg, img, audio, dur,
            subtitle_text = line,
            scene_idx     = i,
            tmpdir        = tmpdir,
            width         = args.width,
            height        = args.height,
            zoom_in       = (i % 2 == 0),
            font          = font,
            add_subtitles = not args.no_subs
        )
        scene_clips.append(clip)
        print(f"     ✅ {dur:.1f}s")

    # ── concatenate
    print("\n[i] Concatenating scenes ...")
    raw_video = concat_clips(ffmpeg, scene_clips, outdir)

    # ── hook overlay
    final_video = outdir / "final_video.mp4"
    if args.hook:
        print(f"[i] Adding hook overlay: '{args.hook[:60]}'")
        add_hook_overlay(ffmpeg, raw_video, args.hook,
                         final_video, seconds=4.0, font=font)
        raw_video.unlink(missing_ok=True)
    else:
        raw_video.rename(final_video)

    # ── optional background music
    if args.music and Path(args.music).exists():
        print("[i] Mixing background music ...")
        music_vid = outdir / "final_with_music.mp4"
        run([ffmpeg, "-y",
             "-i", str(final_video),
             "-i", str(args.music),
             "-filter_complex",
             "[1:a]volume=0.08[music];[0:a][music]amix=inputs=2:duration=first[a]",
             "-map", "0:v", "-map", "[a]",
             "-c:v", "copy", "-c:a", "aac",
             str(music_vid), "-loglevel", "error"])
        final_video.unlink(missing_ok=True)
        music_vid.rename(final_video)

    # ── thumbnail
    thumb_text = args.thumb_text or args.title.upper()[:20]
    thumb_path = outdir / "thumbnail.jpg"
    make_thumbnail(ffmpeg, matched_images[0], args.title,
                   thumb_text, thumb_path)

    # ── save metadata
    meta = {
        "title":     args.title,
        "hook":      args.hook,
        "lines":     len(lines),
        "duration":  f"{total_dur:.1f}s",
        "language":  args.language,
        "script":    lines
    }
    (outdir / "metadata.json").write_text(
        json.dumps(meta, indent=2, ensure_ascii=False), encoding="utf-8"
    )

    # ── cleanup temp
    shutil.rmtree(tmpdir, ignore_errors=True)

    print(f"\n{'='*55}")
    print(f"[+] DONE!")
    print(f"    Video     : {final_video}")
    print(f"    Thumbnail : {thumb_path}")
    print(f"    Duration  : {total_dur:.1f}s ({total_dur/60:.1f} min)")
    print(f"    Scenes    : {len(lines)}")
    print(f"{'='*55}")


if __name__ == "__main__":
    main()
