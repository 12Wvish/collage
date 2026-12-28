# Video Optimizer — Local (Windows)

Split a video into 2 parts and generate viral metadata (titles, hooks,
descriptions, hashtags), thumbnails, and hook-overlaid videos — all on
your own machine, no Colab.

## Install (one time)

    cd c:\Users\dipan\offi\video-optimizer-local
    python -m pip install -r requirements.txt

Notes:
- ffmpeg is bundled via `imageio-ffmpeg` — no separate install needed.
- Whisper runs on CPU by default (fast enough). `--gpu` tries the GPU but
  requires the CUDA build of torch plus cuBLAS DLLs; without them it falls
  back to CPU automatically.
- Works on Python 3.13: audio is decoded with ffmpeg, not PyAV.

## Run

Quick engine (fast, no AI model download):

    python optimizer.py "C:\path\to\video.mp4"

AI engine (FLAN-T5, better titles, downloads ~1 GB once):

    python optimizer.py "C:\path\to\video.mp4" --engine ai

Options:

    --ratio 0.5     split point (0.5 = equal halves)
    --whisper small tiny/base/small/medium accuracy
    --engine quick|ai
    --outdir D:\somewhere

Or drag a video onto `run_optimizer.bat` (pass it as the argument),
or run in PowerShell:

    .\run_optimizer.bat "C:\path\to\video.mp4"

## Output

    output\
      part1.mp4 / part2.mp4            raw split parts
      part1_final.mp4 / part2_final    with hook text burned into first seconds
      thumbnail_part1.jpg / _part2     YouTube-style thumbnails
      part1_metadata.txt / _part2      title / hook / description / hashtags / tags
      all_metadata.json                everything as JSON

## Tips

- Rename files to plain English (no Hindi/emoji characters) before running —
  some tools choke on those paths. The script copies input to a safe name,
  but a short path avoids surprises.
- Big 720p files (~400 MB) take a few minutes to re-encode per part.
- For Hindi speech, Whisper transcribes Hindi fine; the `quick` engine keeps
  hashtags English-based, the `ai` engine responds mostly in English too.
