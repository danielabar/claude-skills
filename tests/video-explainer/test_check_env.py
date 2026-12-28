"""Tests for the video-explainer setup check, using stand-in tools and an empty home folder.

The checksum tests import the module and swap in the hashes of small stand-in files.
"""
import contextlib
import hashlib
import importlib.util
import io
import json
import os
import pathlib
import shlex
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

CHECK = (pathlib.Path(__file__).resolve().parents[2]
         / "plugins/daniela/skills/video-explainer/scripts/check_env.py")


class CheckEnvTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home = pathlib.Path(tmp.name)
        self.bin = self.home / "bin"
        for name, says in {"uname": "arm64", "sw_vers": "15.2", "xcode-select": "/tools", "brew": "",
                           "ffmpeg": "", "uv": "", "pkg-config": ""}.items():
            self.fake(self.bin / name, says)
        self.default = self.home / ".local/share/video-explainer"

    def fake(self, path, says):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(f"#!/bin/sh\necho {shlex.quote(says)}\n")
        path.chmod(0o755)

    def configure(self, **settings):
        path = self.home / ".config/video-explainer/config.json"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(settings))

    def check(self, *args):
        r = subprocess.run(["/usr/bin/python3", str(CHECK), *args], capture_output=True, text=True,
                           env={"HOME": str(self.home), "PATH": str(self.bin)})
        return r.returncode, r.stdout + r.stderr

    def installs(self, out):
        return [line.split("INSTALL: ", 1)[1] for line in out.splitlines() if "INSTALL:" in line]

    def test_quick_setup_is_complete_without_kokoro(self):
        self.fake(self.default / "manim/bin/manim", "Manim Community v0.21.0")
        self.configure(setup="quick")
        code, out = self.check()
        self.assertEqual((code, self.installs(out)), (0, []), out)
        self.assertNotIn("Kokoro", out)

    def test_full_setup_without_kokoro_prints_its_commands(self):
        self.fake(self.default / "manim/bin/manim", "Manim Community v0.21.0")
        code, out = self.check("--setup", "full")
        self.assertEqual(code, 1)
        commands = "\n".join(self.installs(out))
        for expected in ("kokoro-lock.txt", "kokoro-v1.0.onnx", "voices-v1.0.bin"):
            self.assertIn(expected, commands)
        self.assertNotIn("manim-lock.txt", commands)

    def test_another_manim_version_is_a_warning(self):
        self.fake(self.default / "manim/bin/manim", "Manim Community v0.19.0")
        code, out = self.check("--setup", "quick")
        self.assertEqual(code, 0, out)
        self.assertIn("WARNING: version 0.19.0", out)

    def test_poppler_is_needed_only_for_pdfs(self):
        self.fake(self.default / "manim/bin/manim", "Manim Community v0.21.0")
        self.assertEqual(self.check("--setup", "quick")[0], 0)
        code, out = self.check("--setup", "quick", "--pdf")
        self.assertEqual((code, self.installs(out)), (1, ["brew install poppler"]))

    def test_unsupported_computers_get_one_message(self):
        for tool, says in (("uname", "x86_64"), ("sw_vers", "13.6")):
            with self.subTest(tool):
                self.setUp()
                self.fake(self.bin / tool, says)
                code, out = self.check()
                self.assertEqual((code, len(out.strip().splitlines()), self.installs(out)), (1, 1, []), out)
                self.assertIn("Not supported", out)

    def test_commands_quote_a_folder_with_a_space(self):
        folder = self.home / "my tools"
        _, out = self.check("--install-dir", str(folder))
        manim = next(c for c in self.installs(out) if "manim-lock" in c)
        self.assertIn(str(folder / "manim"), shlex.split(manim))

    def test_damaged_model_in_own_folder_is_downloaded_again(self):
        models = self.default / "models"
        models.mkdir(parents=True)
        for name in ("kokoro-v1.0.onnx", "voices-v1.0.bin"):
            (models / name).write_text("not a model")
        _, out = self.check()
        self.assertIn("damaged", out)
        self.assertEqual(sum("curl" in c for c in self.installs(out)), 2)
        self.assertFalse(any("unset" in c for c in self.installs(out)))

    def test_damaged_model_in_the_users_folder_is_left_alone(self):
        theirs = self.home / "theirs"
        theirs.mkdir()
        (theirs / "voices-v1.0.bin").write_text("not a model")
        self.configure(kokoro_models=str(theirs))
        _, out = self.check()
        commands = self.installs(out)
        self.assertFalse([c for c in commands if str(theirs) in c])
        self.assertEqual(sum(str(self.default / "models") in c for c in commands), 2)
        self.assertTrue(any(c.endswith("unset kokoro_models") for c in commands))

    def test_users_tool_that_moved_is_reported_and_replaced_only_in_own_folder(self):
        self.configure(manim_bin="/gone/manim", setup="quick")
        code, out = self.check()
        self.assertEqual(code, 1)
        self.assertIn("manim_bin points to /gone/manim", out)
        self.assertFalse([c for c in self.installs(out) if "/gone" in c])
        self.assertTrue(any(c.endswith("unset manim_bin") for c in self.installs(out)))

    def test_venv_left_without_its_python_is_cleared(self):
        for name in ("manim", "kokoro"):
            (self.default / name).mkdir(parents=True)
        (self.default / "manim/pyvenv.cfg").write_text("")
        _, out = self.check()
        manim, kokoro = (next(c for c in self.installs(out) if f"{n}-lock" in c) for n in ("manim", "kokoro"))
        self.assertIn("--clear", shlex.split(manim))
        # A folder that is not a virtual environment is never cleared.
        self.assertNotIn("--clear", shlex.split(kokoro))

    def test_environment_variable_note_follows_its_missing_line(self):
        for setting, variable, item in (("manim_bin", "MANIM_BIN", "Manim"),
                                        ("kokoro_models", "KOKORO_DIR", "Kokoro voice model")):
            with self.subTest(setting):
                r = subprocess.run(["/usr/bin/python3", str(CHECK)], capture_output=True, text=True,
                                   env={"HOME": str(self.home), "PATH": str(self.bin), variable: "/gone"})
                lines = r.stdout.splitlines()
                note = next(i for i, x in enumerate(lines) if f"also remove {variable}" in x)
                missing = next(i for i, x in enumerate(lines) if x.startswith(f"MISSING   {item}:"))
                self.assertGreater(note, missing, r.stdout)


class ModelChecksumTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home = pathlib.Path(tmp.name)
        env = mock.patch.dict(os.environ, {"HOME": str(self.home)})
        env.start()
        self.addCleanup(env.stop)
        os.environ.pop("KOKORO_DIR", None)
        path = mock.patch.object(sys, "path", [str(CHECK.parent), *sys.path])
        path.start()
        self.addCleanup(path.stop)
        spec = importlib.util.spec_from_file_location("check_env", CHECK)
        self.check_env = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(self.check_env)
        self.check_env.MODEL_FILES = {n: hashlib.sha256(n.encode()).hexdigest() for n in self.check_env.MODEL_FILES}
        self.own = self.home / ".local/share/video-explainer/models"

    def models(self, folder, bad=()):
        folder.mkdir(parents=True)
        for name in self.check_env.MODEL_FILES:
            (folder / name).write_text("damaged" if name in bad else name)

    def check(self):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            self.check_env.check_models(self.own)
        out = out.getvalue()
        return out, [line for line in out.splitlines() if "curl" in line]

    def test_matching_files_need_no_download(self):
        self.models(self.own)
        out, downloads = self.check()
        self.assertEqual((downloads, self.check_env.incomplete), ([], []), out)

    def test_one_bad_file_in_own_folder_is_the_only_download(self):
        self.models(self.own, bad=["voices-v1.0.bin"])
        out, downloads = self.check()
        self.assertEqual(len(downloads), 1, out)
        self.assertIn("voices-v1.0.bin", downloads[0])

    def test_one_bad_file_in_the_users_folder_downloads_both(self):
        theirs = self.home / "theirs"
        self.models(theirs, bad=["voices-v1.0.bin"])
        config = self.home / ".config/video-explainer/config.json"
        config.parent.mkdir(parents=True)
        config.write_text(json.dumps({"kokoro_models": str(theirs)}))
        out, downloads = self.check()
        self.assertEqual(len(downloads), 2, out)
        self.assertIn("unset kokoro_models", out)


if __name__ == "__main__":
    unittest.main()
