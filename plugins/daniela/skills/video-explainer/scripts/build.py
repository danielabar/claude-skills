#!/usr/bin/env python3
"""Build a video from <project-dir>/script.md and <project-dir>/scenes.py.

Usage: python3 build.py <project-dir> [--quality l|m|h|y] [--skip-audio] [--scenes 3,5] [--name NAME]

Steps: build_audio.py (unless --skip-audio) -> render every scene with Manim -> assemble.py.
Quality l = 480p15 (fast, for review), m = 720p30 (final), h = 1080p60,
y = 1080p30 (YouTube upload).
Prints every 'WARN' line from the scenes (visuals running behind the narration), and Manim's output for a
scene that fails.
Use --scenes to re-render only some scenes; assemble still joins all of them, so the others must have
been rendered at the same quality before.
"""
import argparse
import json
import os
import pathlib
import re
import subprocess
import sys

import settings

HERE = pathlib.Path(__file__).resolve().parent

QFLAGS = {"l": ["-ql"], "m": ["-qm"], "h": ["-qh"], "y": ["-qh", "--fps", "30"]}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("project")
    ap.add_argument("--quality", choices=["l", "m", "h", "y"], default="l")
    ap.add_argument("--skip-audio", action="store_true")
    ap.add_argument("--scenes", help="comma-separated scene numbers to render (default: all)")
    ap.add_argument("--name")
    a = ap.parse_args()

    proj = pathlib.Path(a.project).expanduser().resolve()
    manim = settings.find("manim_bin")
    if not manim:
        sys.exit("Manim is not installed. Run check_env.py and follow references/setup.md.")

    if not a.skip_audio:
        subprocess.run([sys.executable, str(HERE / "build_audio.py"), str(proj)], check=True)

    timing = json.loads((proj / "timing.json").read_text())
    wanted = [int(x) for x in a.scenes.split(",")] if a.scenes else sorted(int(k) for k in timing)
    env = dict(os.environ, VIDEO_TIMING=str(proj / "timing.json"), PYTHONPATH=str(HERE))  # for vidlib
    bad = False
    source = (proj / "scenes.py").read_text()
    for n in wanted:
        # Given a name it can't find, Manim renders a file's only scene and exits 0, or asks which to render.
        if not re.search(rf"^class Scene{n}\b", source, re.M):
            print(f"Scene{n}: FAILED, scenes.py has no class Scene{n}")
            bad = True
            continue
        r = subprocess.run([str(manim), *QFLAGS[a.quality], "--media_dir", "./media", "scenes.py", f"Scene{n}"],
                           cwd=proj, env=env, stdin=subprocess.DEVNULL, capture_output=True, text=True)
        lines = (r.stdout + r.stderr).splitlines()
        warns = [x for x in lines if x.startswith("WARN")]
        status = "ok" if r.returncode == 0 else "FAILED"
        print(f"Scene{n}: {status}" + (f", {len(warns)} warning(s)" if warns else ""))
        for w in warns:
            print("   ", w)
        if status == "FAILED":
            bad = True
            print("\n".join(lines[-25:]))
    if bad:
        sys.exit("Some scenes failed. Fix them and re-run with --skip-audio --scenes N.")

    cmd = [sys.executable, str(HERE / "assemble.py"), str(proj), a.quality]
    if a.name:
        cmd += ["--name", a.name]
    subprocess.run(cmd, check=True)


if __name__ == "__main__":
    main()
