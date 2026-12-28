#!/usr/bin/env python3
"""Build per-scene narration audio, one sentence at a time, with Kokoro or macOS `say`.

Usage: python3 build_audio.py <project-dir> [--tts kokoro|say] [--voice NAME] [--speed 1.0]
                              [--pause 0.45] [--tail 1.0]
Engine: --tts, else $VIDEO_TTS, else say if the saved setup is quick, else kokoro if installed, else say.
Voice: --voice, else $VIDEO_VOICE, else af_sarah (kokoro) or the Mac's default voice (say).
Kokoro runs in its own Python environment through kokoro_say.py, with the network blocked.

Reads <project-dir>/script.md (format: see references/script-format.md) and writes
  <project-dir>/audio/sceneN.wav   48 kHz mono, sentences joined with short silences
  <project-dir>/timing.json        per scene: duration, sentence start times, sentences
The audio is the clock: scenes.py waits for these start times (Narrated.at).

Optional <project-dir>/pronunciations.json maps a word to the text spoken instead, e.g.
  {"NASA": "Nassa", "Nguyen": "Win"}
The on-screen text is not affected. Matching is whole-word and case-sensitive.
"""
import argparse
import json
import os
import pathlib
import re
import subprocess
import sys

import settings

HERE = pathlib.Path(__file__).parent

SR = 48000
MODEL_FILES = ("kokoro-v1.0.onnx", "voices-v1.0.bin")


def run(*cmd):
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def duration(path):
    out = subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)])
    return float(out.decode().strip())


def silence(path, secs):
    run("ffmpeg", "-y", "-f", "lavfi", "-i", f"anullsrc=r={SR}:cl=mono", "-t", f"{secs}", str(path))


def check_voice(voice):
    listing = subprocess.check_output(["say", "-v", "?"]).decode()
    # "Eddy (English (UK)) en_GB    # Hello! ...": the name is everything before the language code.
    names = re.findall(r"^(.+?)\s+[a-z]{2,3}_\w+\s+#", listing, re.M)
    if voice not in names:
        good = [n for n in names if "Premium" in n or "Enhanced" in n]
        sys.exit(f"Voice '{voice}' is not installed. Installed Premium/Enhanced voices: {good or 'none'}.\n"
                 "Download voices in System Settings > Accessibility > Spoken Content > System Voice > "
                 "Manage Voices, or pass --voice.")


def find_kokoro():
    """(python, model folder), or None if Kokoro is not installed."""
    python, models = settings.find("kokoro_python"), settings.find("kokoro_models")
    if not python or not models:
        return None
    missing = [f for f in MODEL_FILES if not (models / f).exists()]
    if missing and settings.pointed_to_by("kokoro_models"):
        sys.exit(f"{settings.pointed_to_by('kokoro_models')} points to {models}, which has no {missing[0]}.")
    return None if missing else (python, models)


def synth(tts, voice, speed, jobs, kokoro):
    """jobs: list of (text, wav). Writes each wav as 48 kHz mono."""
    if tts == "say":
        rate = [] if speed == 1.0 else ["-r", str(round(185 * speed))]
        for text, wav in jobs:
            aiff = wav.with_suffix(".aiff")
            run("say", *(["-v", voice] if voice else []), *rate, "-o", str(aiff), text)
            run("ffmpeg", "-y", "-i", str(aiff), "-ar", str(SR), "-ac", "1", str(wav))
        return
    raw = [(text, wav.with_suffix(".k24.wav"), wav) for text, wav in jobs]
    payload = json.dumps([{"text": t, "out": str(r)} for t, r, _ in raw])
    python, models = kokoro
    subprocess.run(["sandbox-exec", "-p", "(version 1)(allow default)(deny network*)",
                    str(python), "-I", str(HERE / "kokoro_say.py"), voice, str(speed)],
                   input=payload.encode(), env=dict(os.environ, KOKORO_DIR=str(models)), check=True,
                   stdout=subprocess.DEVNULL)
    for _, r, wav in raw:
        run("ffmpeg", "-y", "-i", str(r), "-ar", str(SR), "-ac", "1", str(wav))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("project")
    ap.add_argument("--tts", choices=["kokoro", "say"], default=os.environ.get("VIDEO_TTS"))
    ap.add_argument("--voice", default=os.environ.get("VIDEO_VOICE"))
    ap.add_argument("--speed", type=float, default=1.0, help="speaking speed multiplier")
    ap.add_argument("--pause", type=float, default=0.45, help="silence after each sentence (s)")
    ap.add_argument("--tail", type=float, default=1.0, help="silence after the last sentence of a scene (s)")
    a = ap.parse_args()

    proj = pathlib.Path(a.project).expanduser().resolve()
    audio = proj / "audio"
    audio.mkdir(exist_ok=True)
    tts = a.tts or ("say" if settings.load().get("setup") == "quick" else None)
    kokoro = None if tts == "say" else find_kokoro()
    tts = tts or ("kokoro" if kokoro else "say")
    voice = a.voice or ("af_sarah" if tts == "kokoro" else None)
    if tts == "kokoro" and not kokoro:
        sys.exit("Kokoro is not installed. Run check_env.py and follow references/setup.md, or use --tts say.")
    if tts == "say" and voice:
        check_voice(voice)
    print(f"voice engine: {tts}, voice: {voice or 'Mac system default voice'}, speed: {a.speed}")

    fixes = {}
    pron = proj / "pronunciations.json"
    if pron.exists():
        fixes = json.loads(pron.read_text())

    script = (proj / "script.md").read_text()
    parts = re.split(r"\n## (Scene \d+: [^\n]+)\n", "\n" + script)
    if len(parts) < 3:
        sys.exit("No '## Scene N: title' headings found in script.md")

    pause_wav = audio / f"pause_{a.pause}.wav"
    tail_wav = audio / f"tail_{a.tail}.wav"
    silence(pause_wav, a.pause)
    silence(tail_wav, a.tail)

    timing = {}
    for i in range(1, len(parts), 2):
        title, body = parts[i], parts[i + 1]
        n = int(re.match(r"Scene (\d+)", title).group(1))
        m = re.search(r"\*\*Narration\*\*\s*\n\n> (.+?)\n\n", body + "\n\n", re.S)
        if not m:
            sys.exit(f"{title}: no '**Narration**' blockquote found")
        text = " ".join(m.group(1).split())
        sentences = re.split(r"(?<=[.?!])\s+", text)
        clips, starts, t = [], [], 0.0
        jobs = []
        for k, s in enumerate(sentences):
            spoken = s
            for word, said in fixes.items():
                spoken = re.sub(rf"(?<!\w){re.escape(word)}(?!\w)", lambda m: said, spoken)
            jobs.append((spoken, audio / f"s{n}_{k}.wav"))
        synth(tts, voice, a.speed, jobs, kokoro)
        for k, (_, wav) in enumerate(jobs):
            d = duration(wav)
            starts.append(round(t, 3))
            clips.append(wav)
            last = k == len(sentences) - 1
            clips.append(tail_wav if last else pause_wav)
            t += d + (a.tail if last else a.pause)
        listfile = audio / f"scene{n}.txt"
        listfile.write_text("".join(f"file '{c.name}'\n" for c in clips))
        out = audio / f"scene{n}.wav"
        run("ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(listfile), "-ar", str(SR), "-ac", "1", str(out))
        timing[n] = {"title": title, "duration": round(duration(out), 3), "starts": starts,
                     "sentences": sentences}
        print(f"scene {n}: {len(sentences)} sentences, {timing[n]['duration']:.1f}s")

    (proj / "timing.json").write_text(json.dumps(timing, indent=2))
    total = sum(v["duration"] for v in timing.values())
    print(f"total {total:.1f}s ({total / 60:.2f} min) -> {proj / 'timing.json'}")


if __name__ == "__main__":
    main()
