#!/usr/bin/env python3
"""Add MP4 chapter markers, one per scene, to a built video. Standard library plus ffmpeg and ffprobe.

Usage: python3 add_chapters.py <project-dir> [video.mp4] [--out chaptered.mp4]

Reads <project-dir>/timing.json (scene titles and durations; titles are the part of the heading after "Scene N: ").
If <project-dir>/out/mergedN.mp4 files exist their real durations are used for the start times, otherwise the
timing.json durations. The video defaults to the single non-merged mp4 in <project-dir>/out/.
Without --out the video is replaced in place (after the new file passes an ffprobe check; the old one is kept
as <name>.nochapters.mp4 only if --keep is given). Also writes <project-dir>/chapters.txt ("m:ss Title" lines,
the format video sites and show notes use). Does not re-encode (stream copy).
"""
import argparse, json, pathlib, subprocess, sys, tempfile


def dur(p):
    return float(subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(p)]).decode())


def stamp(sec):
    s = int(sec)
    return f"{s // 3600}:{s % 3600 // 60:02d}:{s % 60:02d}" if s >= 3600 else f"{s // 60}:{s % 60:02d}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("project")
    ap.add_argument("video", nargs="?")
    ap.add_argument("--out")
    ap.add_argument("--keep", action="store_true")
    a = ap.parse_args()
    proj = pathlib.Path(a.project).expanduser().resolve()
    timing = json.loads((proj / "timing.json").read_text())
    out_dir = proj / "out"
    if a.video:
        video = pathlib.Path(a.video).expanduser().resolve()
    else:
        cands = [p for p in out_dir.glob("*.mp4") if not p.name.startswith("merged") and "nochapters" not in p.name]
        if len(cands) != 1:
            sys.exit(f"Give the video path; found {len(cands)} candidates in {out_dir}")
        video = cands[0]
    total = dur(video)
    t, rows = 0.0, []
    for n in sorted(timing, key=int):
        title = timing[n]["title"].split(":", 1)[-1].strip()
        merged = out_dir / f"merged{n}.mp4"
        d = dur(merged) if merged.exists() else timing[n]["duration"]
        rows.append((t, min(t + d, total), title))
        t += d
    rows[-1] = (rows[-1][0], total, rows[-1][2])
    meta = [";FFMETADATA1"]
    for s, e, title in rows:
        meta += ["[CHAPTER]", "TIMEBASE=1/1000", f"START={int(s * 1000)}", f"END={int(e * 1000)}", f"title={title}"]
    meta_path = pathlib.Path(tempfile.mkdtemp()) / "chapters.ffmeta"
    meta_path.write_text("\n".join(meta) + "\n")
    tmp = video.with_name(video.stem + ".chaptered.mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(video), "-i", str(meta_path), "-map", "0",
                    "-map_metadata", "1", "-map_chapters", "1", "-c", "copy", str(tmp)], check=True)
    got = json.loads(subprocess.check_output(["ffprobe", "-v", "error", "-print_format", "json", "-show_chapters", str(tmp)]))
    if len(got["chapters"]) != len(rows) or abs(dur(tmp) - total) > 0.5:
        sys.exit(f"Chapter check failed: {len(got['chapters'])} chapters for {len(rows)} scenes; {tmp} kept for inspection")
    (proj / "chapters.txt").write_text("".join(f"{stamp(s)} {title}\n" for s, _e, title in rows))
    if a.out:
        tmp.rename(pathlib.Path(a.out).expanduser().resolve())
    else:
        if a.keep:
            video.rename(video.with_name(video.stem + ".nochapters.mp4"))
        tmp.replace(video)
    print(f"{len(rows)} chapters written to {a.out or video}")
    for s, _e, title in rows:
        print(f"  {stamp(s)}  {title}")


if __name__ == "__main__":
    main()
