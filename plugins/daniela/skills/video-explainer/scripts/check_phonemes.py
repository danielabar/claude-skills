#!/usr/bin/env python3
"""Print the phonemes Kokoro will speak for each entry of a project's pronunciations.json, and for any extra
text given, so a respelling can be checked before the audio build.

Usage: python3 check_phonemes.py <project-dir> [extra text ...]

Phoneme key (eSpeak): eɪ is the letter A ("Eigh" gives it; "Ay" gives aɪ, the letter I, so never use "Ay");
iː ee; aɪ eye; oʊ oh; ɐ the article a (a bare "A" gives this).
Letter-by-letter acronyms: "Eigh Ell Ess" (ALS), "Em Ell Eigh" (MLA). Check A, I, E, O and U in particular.
"""
import json
import os
import pathlib
import subprocess
import sys

IN_KOKORO = "--in-kokoro"  # marks the second run, inside the Kokoro environment


def rerun_in_kokoro(args):
    from build_audio import find_kokoro
    kokoro = find_kokoro()
    if not kokoro:
        sys.exit("Kokoro is not installed, so there are no phonemes to check. With the Mac voice, listen to the audio.")
    python, models = kokoro
    return subprocess.run(["sandbox-exec", "-p", "(version 1)(allow default)(deny network*)",
                           str(python), "-I", __file__, IN_KOKORO, *args],
                          env=dict(os.environ, KOKORO_DIR=str(models))).returncode


def show(project, extras):
    from kokoro_onnx import Kokoro
    models = os.environ["KOKORO_DIR"]
    k = Kokoro(os.path.join(models, "kokoro-v1.0.onnx"), os.path.join(models, "voices-v1.0.bin"))
    path = pathlib.Path(project).expanduser() / "pronunciations.json"
    fixes = json.loads(path.read_text()) if path.exists() else {}
    for word, said in fixes.items():
        print(f"{word!r:22} -> {said!r:28} -> {k.tokenizer.phonemize(said, 'en-us')}")
    for extra in extras:
        print(f"{extra!r:22} -> {k.tokenizer.phonemize(extra, 'en-us')}")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    if sys.argv[1] == IN_KOKORO:
        show(sys.argv[2], sys.argv[3:])
    else:
        sys.exit(rerun_in_kokoro(sys.argv[1:]))
