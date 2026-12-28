#!/usr/bin/env python3
"""Report what the video-explainer skill needs and what is missing. Read-only: it never installs anything.

Usage: python3 check_env.py [--setup full|quick] [--pdf] [--install-dir FOLDER]

--setup        full = Kokoro voice, quick = built-in Mac voice (default: the saved choice, else full)
--pdf          also check the tool for reading PDF sources
--install-dir  print install commands for this folder instead of the saved or default one
Each missing item gets an "INSTALL:" line with the command to run once the user has agreed. Install commands
write only to the skill's own install folder, never to an existing tool the user pointed to.
Exits 0 when the chosen setup is complete, 1 when it is not.
"""
import argparse
import hashlib
import pathlib
import shlex
import shutil
import subprocess
import sys

import settings

ASSETS = pathlib.Path(__file__).resolve().parents[1] / "assets"
MANIM_VERSION, KOKORO_VERSION = "0.21.0", "0.6.1"
MODEL_URL = "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.1/"
MODEL_FILES = {
    "kokoro-v1.0.onnx": "beb0d1848dee9a49da392cc3df26958d46cfa35d321edf434f52949153f0df3a",
    "voices-v1.0.bin": "bca610b8308e8d99f32e6fe4197e7ec01679264efed0cac9140fe9c29f1fbf7d",
}
# Disk space including everything the package pulls in. Packages share parts, so the real total is smaller.
BREW_SIZES = {"ffmpeg": "135 MB", "uv": "35 MB", "pkg-config": "1 MB", "cairo": "140 MB",
              "pango": "250 MB", "poppler": "390 MB"}

incomplete = []


def ok(item, note=""):
    print(f"ok        {item}{f' ({note})' if note else ''}")


def missing(item, note, *commands):
    incomplete.append(item)
    print(f"MISSING   {item}: {note}")
    for c in commands:
        print(f"  INSTALL: {c}")


def output(*cmd):
    """The command's output, or None if it is absent or fails."""
    try:
        r = subprocess.run([str(c) for c in cmd], capture_output=True, text=True)
    except OSError:
        return None
    return r.stdout.strip() if r.returncode == 0 else None


def command(*words):
    return " ".join(shlex.quote(str(w)) for w in words)


def check_platform():
    machine, version = output("uname", "-m"), output("sw_vers", "-productVersion")
    if machine != "arm64" or not version or int(version.split(".")[0]) < 14:
        sys.exit("Not supported: this skill needs a Mac with Apple Silicon and macOS 14 or later "
                 f"(this computer: {machine}, macOS {version or 'not found'}).")


def check_user_installed():
    if output("xcode-select", "-p") is None:
        missing("Xcode command line tools", "the user installs these first, by running: xcode-select --install")
    if not shutil.which("brew"):
        missing("Homebrew", "the user installs this first, from https://brew.sh")


def check_brew(name, present):
    if present:
        ok(name)
    else:
        missing(name, f"about {BREW_SIZES[name]} on disk", f"brew install {name}")


def find(name):
    """(path or None, problem or None): like settings.find, but a broken saved location is reported, not fatal."""
    try:
        return settings.find(name), None
    except SystemExit as e:
        return None, str(e)


def stop_using(name):
    """Commands that make the scripts use the skill's own folder again after a fresh install there."""
    if settings.pointed_to_by(name) == name:
        return [command("python3", settings.__file__, "unset", name)]
    return []


def note_variable(name):
    """An environment variable can't be unset by a printed command, so say so."""
    source = settings.pointed_to_by(name)
    if source and source != name:
        print(f"  NOTE: also remove {source} from your environment, or it will still be used")


def environment_commands(folder, lock, *options):
    """Create a Python environment in the skill's install folder and fill it from the lock file."""
    python = folder / "bin/python"
    # An environment left by an interrupted install is filled in, not replaced.
    # Without its Python, uv only replaces it with --clear, which empties the folder: pass it for environments only.
    clear = ["--clear"] if (folder / "pyvenv.cfg").exists() else []
    create = "" if python.exists() else command("uv", "venv", folder, "--python", "3.11", *clear) + " && "
    return create + command("uv", "pip", "install", "--python", python, "--require-hashes", "--no-deps", *options,
                            "-r", ASSETS / lock)


def check_tool(item, setting, version, tested, folder, size, lock, *options):
    """Report on Manim or Kokoro. version is a function from the tool's path to its version, or None if broken."""
    path, problem = find(setting)
    found = version(path) if path else None
    if found == tested:
        ok(item, f"version {found}, {path}")
    elif found:
        ok(item, f"WARNING: version {found}, tested with {tested}, {path}")
    else:
        if path:
            problem = f"{path} does not run"
        missing(item, f"{problem or 'not installed'}; about {size} on disk, plus about 100 MB if uv has to "
                      "download Python 3.11", environment_commands(folder, lock, *options), *stop_using(setting))
        note_variable(setting)


def manim_version(path):
    out = output(path, "--version")
    return out.split()[-1].lstrip("v") if out else None


def kokoro_version(python):
    return output(python, "-I", "-c", "import kokoro_onnx, importlib.metadata as m; print(m.version('kokoro-onnx'))")


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def check_models(own_folder):
    folder, problem = find("kokoro_models")
    bad = {}
    for name, expected in MODEL_FILES.items():
        path = folder / name if folder else None
        if not path or not path.exists():
            bad[name] = "missing"
        elif sha256(path) != expected:
            bad[name] = "damaged (wrong checksum)"
    if not bad:
        ok("Kokoro voice model", f"checksums match, {folder}")
        return
    pointed = settings.pointed_to_by("kokoro_models")
    if pointed and not problem:
        problem = f"in {folder}, which will not be changed: " + ", ".join(f"{n} {why}" for n, why in bad.items())
    download = MODEL_FILES if pointed else bad  # leaving the user's folder means fetching every file
    missing("Kokoro voice model", (problem or ", ".join(f"{n} {why}" for n, why in bad.items()))
            + "; about 340 MB for both files",
            *[command("mkdir", "-p", own_folder) + " && "
              + command("curl", "-fL", "-o", own_folder / n, MODEL_URL + n)
              for n in download], *stop_using("kokoro_models"))
    note_variable("kokoro_models")


def main():
    ap = argparse.ArgumentParser(description="Report what is missing. Installs nothing.")
    ap.add_argument("--setup", choices=["full", "quick"])
    ap.add_argument("--pdf", action="store_true", help="the source is a PDF")
    ap.add_argument("--install-dir")
    a = ap.parse_args()
    check_platform()
    setup = a.setup or settings.load().get("setup", "full")
    folder = settings.absolute(a.install_dir) if a.install_dir else settings.install_dir()
    print(f"setup: {setup}\ninstall folder: {folder}\n")

    check_user_installed()
    for name in ("ffmpeg", "uv", "pkg-config"):
        check_brew(name, shutil.which(name))
    for name, library in (("cairo", "cairo"), ("pango", "pangocairo")):
        check_brew(name, output("pkg-config", "--exists", library) is not None)
    check_tool("Manim", "manim_bin", manim_version, MANIM_VERSION, folder / "manim", "280 MB",
               "manim-lock.txt", "--exclude-newer", "2026-09-29")
    if setup == "full":
        check_tool("Kokoro", "kokoro_python", kokoro_version, KOKORO_VERSION, folder / "kokoro", "130 MB",
                   "kokoro-lock.txt", "--only-binary", ":all:", "--exclude-newer", "2026-09-30")
        check_models(folder / "models")
    else:
        ok("Mac voice", "built in")
    if a.pdf:
        check_brew("poppler", shutil.which("pdftotext"))
    else:
        print("optional  poppler (only for PDF sources; check with --pdf)")

    if incomplete:
        sys.exit(f"\nNot ready. Missing: {', '.join(incomplete)}. Install nothing until the user has agreed.")
    print(f"\nReady: the {setup} setup is complete.")


if __name__ == "__main__":
    main()
