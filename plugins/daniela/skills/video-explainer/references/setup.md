# Setup

How to get from a missing tool to a working setup. `<skill dir>` is the folder that holds `SKILL.md`.

## Steps for Claude

1. **Run the check.** `python3 <skill dir>/scripts/check_env.py`, with `--pdf` if the source is a PDF. It changes nothing. Each missing item has an `INSTALL:` line with the exact command.
2. **Items the user installs first.** If Homebrew or the Xcode command line tools are missing, tell the user how to get them and stop until they are done:
   - Xcode command line tools: `xcode-select --install`
   - Homebrew: the instructions at https://brew.sh
3. **Ask one question.** Show what is missing with the sizes and the install folder, then offer:
   - **Full setup:** everything, with the Kokoro voice, which sounds more natural.
   - **Quick setup:** skips Kokoro and uses the built-in Mac voice. Saves about 470 MB.
   - **By hand:** the user runs the commands themselves.

   Say that they can choose another install folder, or give the location of a Manim or Kokoro they already have.
4. **Save the choices**, only those that differ from the defaults, plus the setup:

   ```bash
   python3 <skill dir>/scripts/settings.py save setup full
   python3 <skill dir>/scripts/settings.py save install_dir "/another/folder"
   python3 <skill dir>/scripts/settings.py save manim_bin "/path/to/manim/bin/manim"
   python3 <skill dir>/scripts/settings.py save kokoro_python "/path/to/kokoro/bin/python"
   python3 <skill dir>/scripts/settings.py save kokoro_models "/folder/with/the/model/files"
   ```

   Save the last three only for tools the user already has.
5. **Run the check again**, then run the `INSTALL:` commands it prints for what the user approved. The Manim install compiles two packages and takes a few minutes.
6. **Run the check once more.** Continue when it ends with "Ready".

If an install command fails, show the error and stop. Do not change a pinned version, drop the checksum option or try another source without asking.

## What gets installed

| Item | Needed | Space on disk |
|---|---|---|
| `ffmpeg`, `uv`, `cairo`, `pango`, `pkg-config` (Homebrew) | always | about 430 MB together, if none of their parts are there yet |
| Manim 0.21.0 | always | about 280 MB |
| Python 3.11 | downloaded by `uv` if the Mac does not have it | about 100 MB |
| Kokoro (`kokoro-onnx` 0.6.1) | full setup | about 130 MB |
| Kokoro voice model, two files | full setup | about 340 MB |
| `poppler` (Homebrew) | PDF sources | about 150 MB more |

- Manim, Kokoro and the voice model go in `~/.local/share/video-explainer/` unless the user picks another folder.
- Package versions are pinned in `<skill dir>/assets/`, and each package is checked against a known checksum. The voice model files are checked the same way. The versions were chosen in autumn 2026.
- `pycairo` and `srt` are compiled during the Manim install. That is why it needs the command line tools, `cairo`, `pango` and `pkg-config`.
- The network is blocked while the Kokoro voice runs.

## Using tools the user already has

The skill reads them and never changes them. A Manim or Kokoro version other than the pinned one gives a warning, because the skill has not been tested with it.

If a saved location stops working, the scripts say which setting is wrong instead of using something else. Correct it with `save`, or go back to the skill's own folder with:

```bash
python3 <skill dir>/scripts/settings.py unset manim_bin
```

The environment variables `MANIM_BIN`, `KOKORO_PY` and `KOKORO_DIR` override the saved locations.

## Uninstalling

Give these to the user to run. If they chose another install folder, use that one, and check that it holds nothing else.

```bash
rm -r ~/.local/share/video-explainer
rm -r ~/.config/video-explainer
```

Homebrew packages can be removed with `brew uninstall`, if nothing else uses them. If `uv` downloaded Python, `uv python uninstall 3.11` removes it; other projects may be using it. Finished videos in `~/video-explainer/` are not touched.
