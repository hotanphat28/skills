import argparse
import json
import os
import shutil
import subprocess
import sys

SKILL_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GSAP_SRC = os.path.join(SKILL_ROOT, "resources", "vendor", "gsap.min.js")


def check_dependencies():
    """Verify FFmpeg, FFprobe, bundled GSAP, and HyperFrames are available."""
    errors = []

    for tool in ("ffmpeg", "ffprobe"):
        if not shutil.which(tool):
            errors.append(f"{tool} not found on PATH.")
            continue
        res = subprocess.run([tool, "-version"], capture_output=True, text=True)
        if res.returncode != 0:
            errors.append(f"{tool} -version failed (exit {res.returncode}).")

    if not os.path.isfile(GSAP_SRC):
        errors.append(f"Bundled GSAP missing at: {GSAP_SRC}")

    npx_bin = shutil.which("npx")
    if not npx_bin:
        errors.append("npx not found on PATH (required for HyperFrames).")
    else:
        res = subprocess.run(
            "npx hyperframes --version",
            shell=True,
            capture_output=True,
            text=True,
        )
        if res.returncode != 0:
            errors.append(
                f"npx hyperframes --version failed (exit {res.returncode}): {res.stderr.strip()}"
            )

    if errors:
        for err in errors:
            print(f"PREFLIGHT ERROR: {err}", file=sys.stderr)
        sys.exit(1)

    print("Preflight OK: ffmpeg, ffprobe, bundled gsap.min.js, and hyperframes verified.")


def build_from_manifest(manifest_path: str):
    """Slice source video and generate HyperFrames configs from a JSON manifest."""
    with open(manifest_path, "r", encoding="utf-8") as f:
        manifest = json.load(f)

    base_dir = manifest["base_dir"]
    source_video = manifest["source_video"]
    clips = manifest["clips"]

    if not os.path.isfile(source_video):
        raise FileNotFoundError(f"Source video missing: {source_video}")

    for item in clips:
        clip_id = item["id"]
        start = item["start"]
        end = item["end"]
        duration = item["duration"]
        cards = item["cards"]

        clip_dir = os.path.join(base_dir, clip_id)
        public_dir = os.path.join(clip_dir, "public")
        vendor_dir = os.path.join(public_dir, "vendor")
        os.makedirs(vendor_dir, exist_ok=True)

        shutil.copy2(GSAP_SRC, os.path.join(vendor_dir, "gsap.min.js"))

        out_video = os.path.join(public_dir, "input-video.mp4")
        print(f"Slicing {clip_id}: {start}s -> {end}s (expected {duration}s)...")
        cmd = [
            "ffmpeg", "-y",
            "-ss", str(start),
            "-to", str(end),
            "-i", source_video,
            "-c:v", "libx264", "-preset", "fast", "-crf", "20",
            "-r", "30", "-g", "30", "-keyint_min", "30",
            "-c:a", "aac", "-b:a", "192k",
            out_video,
        ]
        res = subprocess.run(cmd, capture_output=True, text=True)
        if res.returncode != 0:
            raise RuntimeError(f"ffmpeg failed for {clip_id}: {res.stderr}")

        probe = subprocess.run(
            ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "json", out_video],
            capture_output=True,
            text=True,
        )
        actual_dur = float(json.loads(probe.stdout)["format"]["duration"])
        print(f"  {clip_id} sliced duration: {actual_dur:.3f}s")
        if actual_dur > 60.0:
            raise RuntimeError(f"{clip_id} exceeded 60.0s ({actual_dur:.3f}s)")

        hf_config = {
            "$schema": "https://hyperframes.heygen.com/schema/hyperframes.json",
            "registry": "https://raw.githubusercontent.com/heygen-com/hyperframes/main/registry",
            "paths": {
                "blocks": "compositions",
                "components": "compositions/components",
                "assets": "assets",
            },
            "media": {"autoProxy": True},
            "authoringSkill": "talking-head-recut",
        }
        with open(os.path.join(public_dir, "hyperframes.json"), "w", encoding="utf-8") as f:
            json.dump(hf_config, f, indent=2)

        sb_cards = []
        for idx, c in enumerate(cards):
            sb_cards.append({
                "id": c["id"],
                "intent": c["title"],
                "startSec": c["startSec"],
                "endSec": c["endSec"],
                "accentIndex": idx % 3,
                "zone": "video-overlay",
                "contentHints": {
                    "kicker": c["kicker"],
                    "title": c["title"],
                    "detail": c["detail"],
                },
            })
        storyboard = {
            "schemaVersion": 3,
            "composition": {
                "fps": 30,
                "width": 1080,
                "height": 1920,
                "durationSeconds": duration,
                "layout": "portrait",
                "themeId": "noir",
            },
            "videoTrack": {
                "sourcePath": "input-video.mp4",
                "startSec": 0,
                "endSec": duration,
                "bounds": {"x": 0, "y": 0, "width": 1080, "height": 1920},
            },
            "subtitles": {"enabled": False},
            "cards": sb_cards,
        }
        with open(os.path.join(clip_dir, "storyboard.json"), "w", encoding="utf-8") as f:
            json.dump(storyboard, f, indent=2)

        html_cards = []
        js_calls = []
        for idx, c in enumerate(cards, 1):
            c_dur = round(c["endSec"] - c["startSec"], 2)
            html_cards.append(f"""      <!-- Card {idx} -->
      <div class="card-host clip" data-card-id="card-0{idx}" data-start="{c['startSec']}" data-duration="{c_dur}" data-track-index="2" style="left:0;top:0;width:1080px;height:1920px;visibility:hidden;opacity:0;">
        <div class="card" data-card-id="card-0{idx}">
          <div class="root">
            <div class="content-box" id="c{idx}-box">
              <div class="kicker" id="c{idx}-kicker">{c['kicker']}</div>
              <h1 class="title" id="c{idx}-title">{c['title']}</h1>
              <p class="detail" id="c{idx}-detail">{c['detail']}</p>
            </div>
          </div>
        </div>
      </div>""")
            js_calls.append(f"          animateCard({idx}, {c['startSec']}, {c_dur});")

        cards_joined = "\n".join(html_cards)
        calls_joined = "\n".join(js_calls)

        html_content = f"""<!doctype html>
<html lang="en">
  <head>
    <meta charset="utf-8" />
    <style>
      :root {{
        --bg: #101010;
        --bg-surface: #1A1A1A;
        --text: #F4F4F4;
        --text-muted: #888888;
        --accent-0: #FFC90E;
        --accent-1: #F4F4F4;
        --accent-2: #888888;
        --border: #2A2A2A;
      }}
      * {{ box-sizing: border-box; }}
      html, body {{
        margin: 0; padding: 0; width: 100%; height: 100%; overflow: hidden;
        background: #101010; font-family: "Space Grotesk", sans-serif;
      }}
      #stage {{ position: relative; width: 100%; height: 100%; overflow: hidden; }}
      .video-wrapper {{ position: absolute; left: 0; top: 0; width: 1080px; height: 1920px; overflow: hidden; }}
      .video-wrapper video {{ width: 100%; height: 100%; object-fit: cover; }}
      .card-host {{ position: absolute; pointer-events: none; overflow: hidden; }}
      .card-host .card {{ position: relative; width: 100%; height: 100%; overflow: hidden; }}

      .card .root {{
        width: 100%; height: 100%; display: flex; flex-direction: column;
        justify-content: flex-end; padding: 36px 140px 480px 36px; background: transparent;
      }}
      .card .content-box {{
        background: rgba(26,26,26,0.85); backdrop-filter: blur(12px);
        border: 1px solid var(--border); border-radius: 12px; padding: 40px;
        display: flex; flex-direction: column; gap: 16px;
      }}
      .card .kicker {{
        font-family: "Space Mono", monospace; font-size: 24px; font-weight: 500;
        color: var(--accent-0); letter-spacing: 0.04em; text-transform: uppercase;
      }}
      .card .title {{ font-size: 80px; font-weight: 700; color: var(--text); line-height: 1.1; letter-spacing: -0.02em; margin: 0; }}
      .card .detail {{ font-size: 38px; font-weight: 400; color: var(--text-muted); line-height: 1.4; margin: 0; }}
    </style>
  </head>
  <body>
    <div id="stage" data-composition-id="talking-head-recut" data-start="0" data-duration="{duration}" data-fps="30" data-width="1080" data-height="1920">
      <div class="video-wrapper" id="video-wrap">
        <video id="bg-video" src="input-video.mp4" muted playsinline data-start="0" data-duration="{duration}" data-track-index="1"></video>
      </div>
      <audio id="source-audio" src="input-video.mp4" data-start="0" data-duration="{duration}" data-track-index="10" data-volume="1"></audio>

{cards_joined}

      <script src="vendor/gsap.min.js"></script>
      <script>
        (function () {{
          if (typeof window === 'undefined' || !window.gsap) return;
          const tl = window.gsap.timeline({{ paused: true }});

          function animateCard(id, start, duration) {{
            const host = `.card-host[data-card-id="card-0` + id + `"]`;
            const box = `#c` + id + `-box`;
            const end = start + duration;

            tl.set(host, {{ visibility: "visible" }}, start);
            tl.fromTo(host, {{ opacity: 0 }}, {{ opacity: 1, duration: 0.4, ease: "power2.out" }}, start);
            tl.fromTo(box, {{ y: 40, opacity: 0 }}, {{ y: 0, opacity: 1, duration: 0.6, ease: "back.out(1.2)" }}, start + 0.1);

            tl.to(host, {{ opacity: 0, duration: 0.4, ease: "power2.in" }}, end - 0.4);
            tl.set(host, {{ visibility: "hidden" }}, end);
          }}

{calls_joined}

          window.__timelines = window.__timelines || {{}};
          window.__timelines["talking-head-recut"] = tl;
        }})();
      </script>
    </div>
  </body>
</html>
"""
        with open(os.path.join(public_dir, "index.html"), "w", encoding="utf-8") as f:
            f.write(html_content)

    print(f"All {len(clips)} clips scaffolded, sliced, and configured cleanly.")


def main():
    parser = argparse.ArgumentParser(
        description="Build spotlight clips from a JSON manifest after verifying dependencies."
    )
    parser.add_argument(
        "manifest",
        nargs="?",
        help="Path to the JSON manifest file.",
    )
    parser.add_argument(
        "--check-deps",
        action="store_true",
        help="Only check FFmpeg, FFprobe, bundled GSAP, and HyperFrames availability.",
    )
    args = parser.parse_args()

    check_dependencies()
    if args.check_deps:
        return

    if not args.manifest:
        parser.error("Provide a manifest JSON path or pass --check-deps.")

    build_from_manifest(args.manifest)


if __name__ == "__main__":
    main()
