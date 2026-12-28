#!/usr/bin/env python3
"""Merge each rendered scene with its narration audio, then concatenate into the final video.

Usage: python3 assemble.py <project-dir> <quality: l|m|h|y> [--name final-name]

Expects <project-dir>/media/videos/scenes/<480p15|720p30|1080p60|1080p30>/SceneN.mp4 and audio/sceneN.wav.
Writes <project-dir>/out/<name>.mp4 (default name: the project folder name).
"""
import argparse
import json
import pathlib
import subprocess
import sys

RES = {"l": ("480p15", 15), "m": ("720p30", 30), "h": ("1080p60", 60), "y": ("1080p30", 30)}


def run(*cmd):
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def dur(p):
    return float(subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(p)]).decode())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("project")
    ap.add_argument("quality", choices=RES)
    ap.add_argument("--name")
    a = ap.parse_args()

    proj = pathlib.Path(a.project).expanduser().resolve()
    folder, fps = RES[a.quality]
    vdir = proj / "media" / "videos" / "scenes" / folder
    out_dir = proj / "out"
    out_dir.mkdir(exist_ok=True)
    timing = json.loads((proj / "timing.json").read_text())

    parts = []
    for n in sorted(timing, key=int):
        v = vdir / f"Scene{n}.mp4"
        au = proj / "audio" / f"scene{n}.wav"
        if not v.exists():
            sys.exit(f"Missing {v}. Render the scenes first.")
        o = out_dir / f"merged{n}.mp4"
        # Pad audio to the video length and never cut the tail. Same encoding for every scene so
        # the concat demuxer can join them without re-encoding.
        run("ffmpeg", "-y", "-i", str(v), "-i", str(au), "-map", "0:v:0", "-map", "1:a:0",
            "-c:v", "libx264", "-pix_fmt", "yuv420p", "-r", str(fps), "-c:a", "aac", "-ar", "48000", "-ac", "1",
            "-af", "apad", "-shortest", str(o))
        dv, da, dm = dur(v), dur(au), dur(o)
        flag = "" if dv >= da - 0.15 else "   <-- video shorter than audio"
        print(f"scene {n}: video {dv:.2f}s audio {da:.2f}s merged {dm:.2f}s{flag}")
        parts.append(o)

    lst = out_dir / "concat.txt"
    lst.write_text("".join(f"file '{p.name}'\n" for p in parts))
    final = out_dir / f"{a.name or proj.name}.mp4"
    run("ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy", str(final))
    for p in parts:
        p.unlink()
    lst.unlink()
    streams = subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,duration", "-of", "csv=p=0",
         str(final)]).decode().split()
    print(f"final: {final}  total {dur(final):.1f}s ({dur(final) / 60:.2f} min)  streams: {' '.join(streams)}")


if __name__ == "__main__":
    main()
