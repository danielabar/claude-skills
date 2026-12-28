#!/usr/bin/env python3
"""Where the video-explainer tools are. Every script asks this module.

Usage: python3 settings.py                     show the current settings
       python3 settings.py save NAME VALUE     remember one setting
       python3 settings.py unset NAME          forget one setting

Each location is looked up in this order: environment variable, ~/.config/video-explainer/config.json,
the skill's install folder. The file holds only what the user changed:
  install_dir     folder the skill installs into (default ~/.local/share/video-explainer)
  manim_bin       an existing Manim the user pointed to ($MANIM_BIN)
  kokoro_python   python of an existing Kokoro environment ($KOKORO_PY)
  kokoro_models   folder with the existing Kokoro model files ($KOKORO_DIR)
  setup           "full" (Kokoro voice) or "quick" (built-in Mac voice)
"""
import argparse
import json
import os
import pathlib

ENV_VARS = {"manim_bin": "MANIM_BIN", "kokoro_python": "KOKORO_PY", "kokoro_models": "KOKORO_DIR"}
IN_INSTALL_DIR = {"manim_bin": "manim/bin/manim", "kokoro_python": "kokoro/bin/python", "kokoro_models": "models"}
NAMES = ["install_dir", *ENV_VARS, "setup"]


def absolute(path):
    """Expand ~ without following symlinks: a virtual environment's python is one, and must stay one."""
    return pathlib.Path(os.path.abspath(os.path.expanduser(path)))


def config_path():
    return absolute("~/.config/video-explainer/config.json")


def load():
    path = config_path()
    if not path.exists():
        return {}
    try:
        data = json.loads(path.read_text())
    except ValueError as e:
        raise SystemExit(f"{path} is not valid JSON ({e}). Fix or delete it.")
    if not isinstance(data, dict):
        raise SystemExit(f"{path} must hold a JSON object. Fix or delete it.")
    return data


def write(data):
    path = config_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2) + "\n")


def save(name, value):
    if name == "setup":
        if value not in ("full", "quick"):
            raise SystemExit("setup must be full or quick")
    else:
        value = str(absolute(value))
    write({**load(), name: value})


def unset(name):
    write({k: v for k, v in load().items() if k != name})


def install_dir():
    return absolute(load().get("install_dir", "~/.local/share/video-explainer"))


def pointed_to_by(name):
    """What the user set for this tool: the variable name, the setting name, or None for the install folder."""
    if os.environ.get(ENV_VARS[name]):
        return ENV_VARS[name]
    return name if name in load() else None


def location(name):
    """Where the tool should be, whether or not it is there."""
    if os.environ.get(ENV_VARS[name]):
        return absolute(os.environ[ENV_VARS[name]])
    if name in load():
        return absolute(load()[name])
    return install_dir() / IN_INSTALL_DIR[name]


def find(name):
    """The tool's path, or None if it is not installed. A location the user pointed to must exist."""
    path = location(name)
    if path.exists():
        return path
    source = pointed_to_by(name)
    if source:
        raise SystemExit(f"{source} points to {path}, which does not exist. "
                         f"Correct it, or remove it to use the skill's own install folder.")
    return None


def main():
    ap = argparse.ArgumentParser(description="Show or change where the video-explainer tools are.")
    sub = ap.add_subparsers(dest="command")
    p = sub.add_parser("save")
    p.add_argument("name", choices=NAMES)
    p.add_argument("value")
    p = sub.add_parser("unset")
    p.add_argument("name", choices=NAMES)
    a = ap.parse_args()
    if a.command == "save":
        save(a.name, a.value)
    elif a.command == "unset":
        unset(a.name)
    print(f"settings file: {config_path()}{'' if config_path().exists() else ' (not created yet)'}")
    print(f"setup: {load().get('setup', 'not chosen yet')}")
    print(f"install_dir: {install_dir()}")
    for name in ENV_VARS:
        path = location(name)
        print(f"{name}: {path} (from {pointed_to_by(name) or 'install_dir'}{'' if path.exists() else ', not there'})")


if __name__ == "__main__":
    main()
