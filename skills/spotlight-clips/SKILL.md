---
name: spotlight-clips
description: >-
  Create all possible vertical spotlight clips (max 60s each, 1080x1920 at 30fps,
  Noir theme) from a talking-head source video using FFmpeg, GSAP, and HyperFrames.
  Use when the user asks to extract or create spotlight clips from a video folder.
---

# Spotlight Clips Workflow

Generate all self-contained, high-impact vertical spotlight clips (`<= 60.0s` each)
from a source talking-head `.mp4` video using FFmpeg, GSAP, and HyperFrames.

## Constraints
* Every output clip must be strictly `<= 60.0s` (`1080x1920`, `30/1 fps`, `h264`/`aac`).
* Always run Python via `uv run python`.
* Never use em dashes in generated titles, kickers, details, JSON, or HTML.
* Keep temporary audio/script files in `<Artifact Directory Path>/scratch/` and delete `scratch/` when done.

## Steps

### 0. Preflight Check (FFmpeg, GSAP, and HyperFrames)
Before probing, slicing, or rendering, verify all required tools and assets exist:
1. Check `ffmpeg` and `ffprobe` on `PATH`:
   `ffmpeg -version` and `ffprobe -version`
2. Check bundled GSAP exists:
   [gsap.min.js](./resources/vendor/gsap.min.js)
3. Check `npx` / HyperFrames is available:
   `npx hyperframes --version`
4. Or run the script preflight check directly:
   `uv run python .agents/skills/spotlight-clips/scripts/build_clips.py --check-deps`

If any check fails, stop immediately and report the exact missing tool or file.

### 1. Probe Source Video and Extract Audio
Extract a mono 16 kHz MP3 into `<Artifact Directory Path>/scratch/` and run `silencedetect`:
* `ffprobe -v error -show_entries format=duration -show_entries stream=width,height,r_frame_rate,codec_name,codec_type -of json <source.mp4>`
* `ffmpeg -y -i <source.mp4> -vn -ac 1 -ar 16000 -b:a 48k <scratch/audio-full.mp3>`
* `ffmpeg -i <scratch/audio-full.mp3> -af silencedetect=noise=-32dB:d=0.35 -f null -`

### 2. Inspect Full Audio and Verify Sub-Second Boundaries
1. Listen to `<scratch/audio-full.mp3>` via `read_file` to map self-contained topics (`<= 60.0s` each).
2. If outdoor ambient noise causes `silencedetect` to return 0 intervals, rely directly on audio playback timestamps.
3. Slice candidate MP3 windows into `<scratch/>` and listen to each start and end via `read_file` to confirm clean sentence boundaries with zero clipped words.

### 3. Slice Videos and Build Compositions
Write a JSON manifest matching the schema consumed by [build_clips.py](./scripts/build_clips.py) and run:
`uv run python .agents/skills/spotlight-clips/scripts/build_clips.py <manifest.json>`

The script will:
1. Run the Step 0 preflight check automatically.
2. Create `clip1/public/vendor` through `clipN/public/vendor` and copy [gsap.min.js](./resources/vendor/gsap.min.js).
3. Slice each `public/input-video.mp4` with keyframe alignment:
   `ffmpeg -y -ss <start> -to <end> -i <source> -c:v libx264 -preset fast -crf 20 -r 30 -g 30 -keyint_min 30 -c:a aac -b:a 192k <out>`
4. Verify each sliced duration with `ffprobe` (`<= 60.0s`).
5. Generate `public/hyperframes.json`, `storyboard.json`, and `public/index.html` (Noir theme, `padding: 36px 140px 480px 36px;`, 4 timed GSAP cards).

### 4. Render Sequentially with Hardware GPU
```powershell
$clips = @('clip1', 'clip2', '...')
$env:PRODUCER_BROWSER_GPU_MODE="hardware"
foreach ($c in $clips) {
    Set-Location "<target-folder>\$c"
    npx hyperframes render public --skill=talking-head-recut -o output.mp4 --fps 30
    if ($LASTEXITCODE -ne 0) { Write-Error "Render failed for $c"; exit $LASTEXITCODE }
}
```

### 5. Verify Outputs and Clean Up
1. Delete `<Artifact Directory Path>/scratch/`.
2. Run `ffprobe` on every `clipX/output.mp4` to verify duration `<= 60.0s`, `1080x1920`, `30/1 fps`, `h264`, and `aac`.
3. Verify the target folder contains only the source video and `clip1` through `clipN`.
