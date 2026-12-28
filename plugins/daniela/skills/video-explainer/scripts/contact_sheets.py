#!/usr/bin/env python3
"""Make contact sheets of rendered scenes so layouts can be checked by eye.

Usage: python3 contact_sheets.py <project-dir> <quality: l|m|h> [--scenes 2,5]

For each scene, grabs one frame just before each sentence starts (the state after the previous
sentence's visuals) plus one near the end, and tiles them 3 per row into
<project-dir>/frames/sheetN.png. Open the sheets with the Read tool and check for overlapping labels,
text running off the edge, text too small to read, and visuals that do not match the sentence.
"""
import argparse
import json
import pathlib
import subprocess

RES = {"l": "480p15", "m": "720p30", "h": "1080p60", "y": "1080p30"}
W, H = 480, 270


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("project")
    ap.add_argument("quality", choices=RES)
    ap.add_argument("--scenes")
    a = ap.parse_args()
    proj = pathlib.Path(a.project).expanduser().resolve()
    timing = json.loads((proj / "timing.json").read_text())
    frames = proj / "frames"
    frames.mkdir(exist_ok=True)
    wanted = a.scenes.split(",") if a.scenes else sorted(timing, key=int)
    for n in wanted:
        v = timing[str(n)]
        src = proj / "media" / "videos" / "scenes" / RES[a.quality] / f"Scene{n}.mp4"
        ends = [s - 0.1 for s in v["starts"][1:]] + [v["duration"] - 1.2]
        outs = []
        for k, e in enumerate(ends):
            o = frames / f"s{n}_{k:02d}.png"
            subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", f"{max(e, 0):.2f}", "-i", str(src),
                            "-frames:v", "1", "-vf", f"scale={W}:-1", str(o)], check=True)
            outs.append(o)
        cols = 3
        ins = sum([["-i", str(o)] for o in outs], [])
        layout = "|".join(f"{(i % cols) * W}_{(i // cols) * H}" for i in range(len(outs)))
        sheet = frames / f"sheet{n}.png"
        if len(outs) == 1:
            outs[0].replace(sheet)
        else:
            subprocess.run(["ffmpeg", "-y", "-v", "error", *ins, "-filter_complex",
                            f"xstack=inputs={len(outs)}:layout={layout}", str(sheet)], check=True)
        for o in outs:
            o.unlink(missing_ok=True)
        print(f"scene {n}: {sheet}")


if __name__ == "__main__":
    main()
