"""Tests for the video-explainer settings module. Run from the repo root:

    /usr/bin/python3 -m unittest discover -s tests/video-explainer
"""
import json
import os
import pathlib
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

SCRIPTS = pathlib.Path(__file__).resolve().parents[2] / "plugins/daniela/skills/video-explainer/scripts"
sys.path.insert(0, str(SCRIPTS))
import settings  # noqa: E402


class SettingsTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home = pathlib.Path(tmp.name)
        self.env = {k: v for k, v in os.environ.items() if k not in settings.ENV_VARS.values()}
        self.env["HOME"] = str(self.home)
        patch = mock.patch.dict(os.environ, self.env, clear=True)
        patch.start()
        self.addCleanup(patch.stop)
        self.config = self.home / ".config/video-explainer/config.json"
        self.default = self.home / ".local/share/video-explainer"

    def write_config(self, data):
        self.config.parent.mkdir(parents=True, exist_ok=True)
        self.config.write_text(data if isinstance(data, str) else json.dumps(data))

    def make_file(self, relative):
        path = self.home / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.touch()
        return path

    def test_nothing_set_uses_default_folder(self):
        self.assertEqual(settings.location("manim_bin"), self.default / "manim/bin/manim")
        self.assertEqual(settings.location("kokoro_python"), self.default / "kokoro/bin/python")
        self.assertEqual(settings.location("kokoro_models"), self.default / "models")

    def test_missing_tool_in_default_folder_is_not_installed(self):
        self.assertIsNone(settings.find("manim_bin"))

    def test_saved_location_is_used(self):
        manim = self.make_file("tools/manim")
        self.write_config({"manim_bin": str(manim)})
        self.assertEqual(settings.find("manim_bin"), manim)

    def test_environment_variable_wins(self):
        saved, from_env = self.make_file("saved/manim"), self.make_file("env/manim")
        self.write_config({"manim_bin": str(saved)})
        os.environ["MANIM_BIN"] = str(from_env)
        self.assertEqual(settings.find("manim_bin"), from_env)

    def test_saved_location_that_moved_is_an_error(self):
        self.write_config({"manim_bin": "/gone/manim"})
        with self.assertRaises(SystemExit) as caught:
            settings.find("manim_bin")
        self.assertIn("manim_bin", str(caught.exception))
        self.assertIn("/gone/manim", str(caught.exception))

    def test_environment_location_that_moved_names_the_variable(self):
        os.environ["MANIM_BIN"] = "/gone/manim"
        with self.assertRaises(SystemExit) as caught:
            settings.find("manim_bin")
        self.assertIn("MANIM_BIN", str(caught.exception))

    def test_one_broken_location_does_not_affect_the_others(self):
        manim = self.make_file("tools/manim")
        self.write_config({"manim_bin": str(manim), "kokoro_python": "/gone/python"})
        self.assertEqual(settings.find("manim_bin"), manim)

    def test_invalid_json_names_the_file_and_leaves_it_alone(self):
        self.write_config("{not json")
        for action in (lambda: settings.find("manim_bin"), lambda: settings.save("setup", "quick")):
            with self.assertRaises(SystemExit) as caught:
                action()
            self.assertIn(str(self.config), str(caught.exception))
        self.assertEqual(self.config.read_text(), "{not json")

    def test_saving_one_keeps_the_others(self):
        settings.save("kokoro_models", "/a/models")
        settings.save("manim_bin", "/b/manim")
        settings.save("setup", "full")
        self.assertEqual(json.loads(self.config.read_text()),
                         {"kokoro_models": "/a/models", "manim_bin": "/b/manim", "setup": "full"})

    def test_unset_removes_only_that_setting(self):
        self.write_config({"kokoro_models": "/a/models", "setup": "full"})
        settings.unset("kokoro_models")
        self.assertEqual(json.loads(self.config.read_text()), {"setup": "full"})

    def test_all_tools_follow_another_install_folder(self):
        settings.save("install_dir", "/elsewhere")
        self.assertEqual([str(settings.location(n)) for n in settings.ENV_VARS],
                         ["/elsewhere/manim/bin/manim", "/elsewhere/kokoro/bin/python", "/elsewhere/models"])

    def test_missing_kokoro_in_another_install_folder_is_not_an_error(self):
        settings.save("install_dir", str(self.home / "elsewhere"))
        settings.save("setup", "quick")
        self.assertIsNone(settings.find("kokoro_python"))
        self.assertIsNone(settings.find("kokoro_models"))

    def test_tilde_and_spaces(self):
        manim = self.make_file("my tools/manim")
        self.write_config({"manim_bin": "~/my tools/manim"})
        self.assertEqual(settings.find("manim_bin"), manim)

    def test_symlinked_python_is_not_resolved(self):
        # A virtual environment's python is a symlink; following it would leave the environment.
        real = self.make_file("real/python")
        link = self.home / "venv/bin/python"
        link.parent.mkdir(parents=True)
        link.symlink_to(real)
        self.write_config({"kokoro_python": str(link)})
        self.assertEqual(settings.find("kokoro_python"), link)

    def test_command_line(self):
        def cli(*args):
            return subprocess.run(["/usr/bin/python3", str(SCRIPTS / "settings.py"), *args],
                                  env=self.env, capture_output=True, text=True)
        self.assertEqual(cli("save", "manim_bin", "/gone/my manim").returncode, 0)
        shown = cli()
        self.assertEqual(shown.returncode, 0)
        self.assertIn("/gone/my manim", shown.stdout)
        self.assertEqual(cli("unset", "manim_bin").returncode, 0)
        self.assertNotIn("/gone", cli().stdout)
        self.assertNotEqual(cli("save", "setup", "huge").returncode, 0)


if __name__ == "__main__":
    unittest.main()
