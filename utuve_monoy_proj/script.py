"""
=============================================================
  BHAKTI KATHA YOUTUBE VIDEO GENERATOR
  Channel: Shri Krishna Rasdhara

  HOW TO USE:
    1. Edit ONLY the section marked "✏️  EDIT YOUR SCRIPT HERE"
    2. Run:  python script.py
    3. Output → output/<title>.mp4

  Video length = voice length exactly.
  Speaker footage loops automatically if script is longer than source.
=============================================================
"""

# ─────────────────────────────────────────────────────────────
# ✏️  EDIT YOUR SCRIPT HERE  (change this every episode)
# ─────────────────────────────────────────────────────────────

VIDEO_TITLE = "कर्म और भाग्य का रहस्य | Shri Krishna Rasdhara"

# First line spoken after galaxy animation
INTRO_LINE = (
    "राधे राधे! मैं ममता कृष्णप्रिया आपका स्वागत करती हूँ "
    "अपने आध्यात्मिक परिवार श्रीकृष्ण रसधारा में।"
)

# Main katha — each string = one paragraph (natural pause between them)
# Add or remove paragraphs freely; video length adjusts automatically.
KATHA_PARAGRAPHS = [
    "आज की कथा आपके जीवन को बदल सकती है।",
    "आज जो कथा आप सुनने जा रहे हैं, वो आपको अपने कर्मों, अपनी जिम्मेदारियों "
    "और भगवान के प्रति समर्पण का वास्तविक अर्थ समझाएगी।",
    "क्योंकि अक्सर मनुष्य गलती स्वयं करता है, लेकिन जब उसके परिणाम सामने आते हैं, "
    "तब दोष भगवान के ऊपर डाल देता है।",
    "कोई कहता है — भगवान ने ऐसा करवाया। कोई कहता है — मेरी किस्मत में यही लिखा था।",
    "लेकिन क्या यही सच्चा आध्यात्मिक ज्ञान है?",
    "श्रीमद्भगवद्गीता में भगवान श्रीकृष्ण ने अर्जुन से कहा — "
    "हे पार्थ, मैं किसी के पापों का कारण नहीं हूँ, और न ही किसी के पुण्यों का।",
    "मनुष्य अपने कर्मों से बंधा हुआ है। जो बोओगे, वही काटोगे।",
    "इसलिए अपने हर कार्य को भगवान को अर्पित करके करो। फल की चिंता मत करो।",
    "यही कर्मयोग है, यही भक्ति है, यही मुक्ति का मार्ग है।",
    "राधे राधे! इस कथा को अपने जीवन में उतारिए और भगवान की कृपा सदा आप पर बनी रहे।",
]

# Final line before channel card
OUTRO_LINE = (
    "जय श्रीकृष्ण! इस कथा को like करें, channel को subscribe करें "
    "और घंटी दबाएं ताकि हर नई कथा आप तक पहुंचे। राधे राधे!"
)

# ─────────────────────────────────────────────────────────────
# ⚙️  FIXED SETTINGS — do not change
# ─────────────────────────────────────────────────────────────

import math, os, shutil, subprocess, wave
from pathlib import Path

BASE_DIR     = Path(__file__).parent
SOURCE_VIDEO = BASE_DIR / "bha.mp4"
OUTPUT_DIR   = BASE_DIR / "output"
TEMP_DIR     = BASE_DIR / "_temp"

OUTPUT_DIR.mkdir(exist_ok=True)
TEMP_DIR.mkdir(exist_ok=True)

# Source video fixed timestamps (analysed from bha.mp4)
GALAXY_DUR        = 8                      # seconds — cosmic galaxy animation
SPEAKER_START_TS  = "00:00:08"
SPEAKER_AVAIL_SEC = (54 * 60 + 49) - 8    # 3281s of speaker footage available
CHANNEL_CARD_TS   = "00:54:30"
CHANNEL_CARD_DUR  = 19                    # seconds

# ── Detect ffmpeg ──────────────────────────────────────────
def find_ffmpeg():
    ff = shutil.which("ffmpeg")
    if ff:
        return ff
    try:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except Exception:
        pass
    raise RuntimeError("ffmpeg not found. Install it or `pip install imageio-ffmpeg`.")

FFMPEG = find_ffmpeg()
print(f"[OK] ffmpeg: {FFMPEG}")

# ── Helpers ────────────────────────────────────────────────
def run(cmd, desc=""):
    print(f"  → {desc}")
    r = subprocess.run([str(c) for c in cmd], capture_output=True, text=True)
    if r.returncode != 0:
        print("STDERR:", r.stderr[-600:])
        raise RuntimeError(f"Command failed: {cmd[0]}")
    return r

def wav_duration(path):
    with wave.open(str(path), "rb") as w:
        return w.getnframes() / w.getframerate()

# ══════════════════════════════════════════════════════════
# STEP 1 — Generate Hindi TTS voice-over
# ══════════════════════════════════════════════════════════
print("\n[STEP 1] Generating voice-over (gTTS Hindi)...")

from gtts import gTTS

def make_tts(text, out_path):
    mp3 = out_path.with_suffix(".mp3")
    gTTS(text=text, lang="hi", slow=False).save(str(mp3))
    run([FFMPEG, "-y", "-i", mp3, "-ar", "44100", "-ac", "2", out_path], "mp3→wav")
    mp3.unlink(missing_ok=True)

segments = (
    [("intro", INTRO_LINE)] +
    [(f"katha_{i:02d}", p) for i, p in enumerate(KATHA_PARAGRAPHS, 1)] +
    [("outro", OUTRO_LINE)]
)

tts_files = []
for tag, text in segments:
    out_wav = TEMP_DIR / f"seg_{tag}.wav"
    label = text[:55] + "..." if len(text) > 55 else text
    print(f"  [{tag}] {label}")
    make_tts(text, out_wav)
    tts_files.append(out_wav)

print(f"  [OK] {len(tts_files)} segments generated.")

# ══════════════════════════════════════════════════════════
# STEP 2 — Concatenate segments → single voice track
# ══════════════════════════════════════════════════════════
print("\n[STEP 2] Concatenating voice track...")

concat_list = TEMP_DIR / "concat.txt"
with open(concat_list, "w", encoding="utf-8") as f:
    for seg in tts_files:
        f.write(f"file '{seg.as_posix()}'\n")

voice_track = TEMP_DIR / "voiceover_full.wav"
run([FFMPEG, "-y", "-f", "concat", "-safe", "0",
     "-i", concat_list, voice_track], "merge segments")

voice_dur = wav_duration(voice_track)   # exact measured duration
total_dur = GALAXY_DUR + voice_dur + CHANNEL_CARD_DUR

print(f"  [OK] Voice: {voice_dur:.2f}s  |  Total video: {total_dur:.2f}s ({total_dur/60:.1f} min)")

# ══════════════════════════════════════════════════════════
# STEP 3 — Extract video sections from source
# ══════════════════════════════════════════════════════════
print("\n[STEP 3] Extracting video sections...")

need = math.ceil(voice_dur)   # exact speaker seconds needed

# 3a. Galaxy intro (always 8s)
galaxy_clip = TEMP_DIR / "clip_galaxy.mp4"
run([FFMPEG, "-y",
     "-ss", "00:00:00", "-t", str(GALAXY_DUR),
     "-i", SOURCE_VIDEO,
     "-c:v", "libx264", "-crf", "18", "-preset", "fast", "-an",
     galaxy_clip], f"galaxy intro ({GALAXY_DUR}s)")

# 3b. Speaker clip — trimmed to exact voice length, loops if script is longer
if need <= SPEAKER_AVAIL_SEC:
    speaker_clip = TEMP_DIR / "clip_speaker.mp4"
    run([FFMPEG, "-y",
         "-ss", SPEAKER_START_TS,
         "-i", SOURCE_VIDEO,
         "-t", str(need),
         "-c:v", "libx264", "-crf", "18", "-preset", "fast", "-an",
         speaker_clip], f"speaker trim to {need}s")
else:
    loops = math.ceil(need / SPEAKER_AVAIL_SEC)
    print(f"  Script longer than source — looping speaker footage {loops}x")
    raw = TEMP_DIR / "clip_speaker_raw.mp4"
    run([FFMPEG, "-y",
         "-ss", SPEAKER_START_TS,
         "-i", SOURCE_VIDEO,
         "-t", str(SPEAKER_AVAIL_SEC),
         "-c:v", "libx264", "-crf", "18", "-preset", "fast", "-an",
         raw], "extract full speaker section")
    loop_list = TEMP_DIR / "loop_list.txt"
    with open(loop_list, "w") as f:
        for _ in range(loops):
            f.write(f"file '{raw.as_posix()}'\n")
    looped = TEMP_DIR / "clip_speaker_looped.mp4"
    run([FFMPEG, "-y",
         "-f", "concat", "-safe", "0",
         "-i", loop_list,
         "-t", str(need),
         "-c", "copy", looped], f"loop+trim to {need}s")
    speaker_clip = looped

# 3c. Channel card (always 19s)
channel_card = TEMP_DIR / "clip_channel_card.mp4"
run([FFMPEG, "-y",
     "-ss", CHANNEL_CARD_TS, "-t", str(CHANNEL_CARD_DUR),
     "-i", SOURCE_VIDEO,
     "-c:v", "libx264", "-crf", "18", "-preset", "fast", "-an",
     channel_card], f"channel card ({CHANNEL_CARD_DUR}s)")

print("  [OK] Video sections ready.")

# ══════════════════════════════════════════════════════════
# STEP 4 — Join video clips
# ══════════════════════════════════════════════════════════
print("\n[STEP 4] Joining video clips...")

vid_list = TEMP_DIR / "vid_concat.txt"
with open(vid_list, "w") as f:
    for clip in [galaxy_clip, speaker_clip, channel_card]:
        f.write(f"file '{clip.as_posix()}'\n")

video_no_audio = TEMP_DIR / "video_silent.mp4"
run([FFMPEG, "-y",
     "-f", "concat", "-safe", "0",
     "-i", vid_list, "-c", "copy",
     video_no_audio], "concat clips")

# ══════════════════════════════════════════════════════════
# STEP 5 — Build audio track
#   silence (8s) + voice + silence (19s)
#   Silence durations are taken from actual clip durations.
# ══════════════════════════════════════════════════════════
print("\n[STEP 5] Building audio track...")

sil_intro = TEMP_DIR / "sil_intro.wav"
sil_outro = TEMP_DIR / "sil_outro.wav"

run([FFMPEG, "-y", "-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo",
     "-t", str(GALAXY_DUR), sil_intro], f"intro silence ({GALAXY_DUR}s)")

run([FFMPEG, "-y", "-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo",
     "-t", str(CHANNEL_CARD_DUR), sil_outro], f"outro silence ({CHANNEL_CARD_DUR}s)")

audio_list = TEMP_DIR / "audio_concat.txt"
with open(audio_list, "w") as f:
    for seg in [sil_intro, voice_track, sil_outro]:
        f.write(f"file '{seg.as_posix()}'\n")

full_audio = TEMP_DIR / "full_audio.wav"
run([FFMPEG, "-y", "-f", "concat", "-safe", "0",
     "-i", audio_list, full_audio], "full audio track")

actual_audio = wav_duration(full_audio)
print(f"  [OK] Audio track: {actual_audio:.2f}s  (expected {total_dur:.2f}s)")

# ══════════════════════════════════════════════════════════
# STEP 6 — Merge video + audio → final output
#   -shortest trims to exact audio length as safety net.
# ══════════════════════════════════════════════════════════
print("\n[STEP 6] Merging video + audio...")

safe_title = (VIDEO_TITLE
              .replace(" ", "_")
              .replace("|", "")
              .replace("/", "-")[:50])
final_output = OUTPUT_DIR / f"{safe_title}.mp4"

run([FFMPEG, "-y",
     "-i", video_no_audio,
     "-i", full_audio,
     "-map", "0:v:0", "-map", "1:a:0",
     "-c:v", "copy",
     "-c:a", "aac", "-b:a", "128k",
     "-shortest",
     final_output], "final merge")

# ══════════════════════════════════════════════════════════
# STEP 7 — Cleanup temp files
# ══════════════════════════════════════════════════════════
print("\n[STEP 7] Cleaning up...")
shutil.rmtree(TEMP_DIR, ignore_errors=True)

# ══════════════════════════════════════════════════════════
# DONE
# ══════════════════════════════════════════════════════════
size_mb = final_output.stat().st_size / 1024 / 1024
m, s = divmod(int(total_dur), 60)

print(f"""
╔══════════════════════════════════════════════════════╗
║  ✅  VIDEO READY!                                    ║
╠══════════════════════════════════════════════════════╣
║  📁  {str(final_output.name):<48}║
║  ⏱️   Duration : {m}m {s:02d}s  (matches script length)       ║
║  📦  Size     : {size_mb:.1f} MB                              ║
╠══════════════════════════════════════════════════════╣
║  Breakdown:                                          ║
║    Galaxy intro  : {GALAXY_DUR}s                              ║
║    Katha (voice) : {voice_dur:.1f}s  ({voice_dur/60:.1f} min)                ║
║    Channel card  : {CHANNEL_CARD_DUR}s                             ║
╠══════════════════════════════════════════════════════╣
║  YouTube Upload Checklist:                           ║
║  • Title   : {VIDEO_TITLE[:40]:<40}  ║
║  • Tags    : bhakti katha, krishna katha,            ║
║              radhe krishna, hindi katha, adhyatmik   ║
║  • Thumbnail: use bright close-up of speaker         ║
╚══════════════════════════════════════════════════════╝
""")
