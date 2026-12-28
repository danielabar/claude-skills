"""Tests for build.py and build_audio.py, using stand-in tools and an empty home folder."""
import json
import pathlib
import shlex
import subprocess
import tempfile
import unittest

SCRIPTS = pathlib.Path(__file__).resolve().parents[2] / "plugins/daniela/skills/video-explainer/scripts"


class BuildTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home = pathlib.Path(tmp.name)
        self.bin = self.home / "bin"
        self.project = self.home / "project"
        self.project.mkdir()

    def fake(self, path, body):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(f"#!/bin/sh\n{body}\n")
        path.chmod(0o755)

    def configure(self, **settings):
        path = self.home / ".config/video-explainer/config.json"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(settings))

    def run_script(self, script, *args):
        r = subprocess.run(["/usr/bin/python3", str(SCRIPTS / script), str(self.project), *args],
                           capture_output=True, text=True,
                           env={"HOME": str(self.home), "PATH": f"{self.bin}:/usr/bin:/bin"})
        return r.returncode, r.stdout + r.stderr

    def render(self, manim_says, *args):
        self.fake(self.home / ".local/share/video-explainer/manim/bin/manim", f"echo {shlex.quote(manim_says)}")
        (self.project / "timing.json").write_text('{"1": {}}')
        (self.project / "scenes.py").write_text("class Scene1(Narrated):\n    pass\n")
        return self.run_script("build.py", "--skip-audio", *args)

    def test_a_label_containing_error_does_not_fail_the_scene(self):
        _, out = self.render("Standard Error")
        self.assertIn("Scene1: ok", out)

    def test_a_scene_missing_from_scenes_py_fails(self):
        code, out = self.render("Rendered Scene1", "--scenes", "9")
        self.assertEqual(code, 1)
        self.assertIn("Scene9: FAILED", out)

    def narrate(self, narration, pronunciations):
        """Run build_audio.py with stand-ins; return what `say` was asked to speak."""
        log = self.home / "said.txt"
        self.fake(self.bin / "say", f'echo "$@" >> {shlex.quote(str(log))}')
        self.fake(self.bin / "ffmpeg", "exit 0")
        self.fake(self.bin / "ffprobe", "echo 1.0")
        (self.project / "script.md").write_text(f"\n## Scene 1: A\n\n**Narration**\n\n> {narration}\n\n")
        (self.project / "pronunciations.json").write_text(json.dumps(pronunciations))
        code, out = self.run_script("build_audio.py")
        self.assertEqual(code, 0, out)
        return log.read_text()

    def test_saved_quick_setup_never_looks_for_kokoro(self):
        self.configure(setup="quick", kokoro_python="/gone/python")
        self.assertIn("Hello.", self.narrate("Hello.", {}))

    def test_respellings_of_names_ending_in_symbols(self):
        self.configure(setup="quick")
        said = self.narrate("Use C++, C# or C.", {"C++": "see plus plus", "C#": "see sharp"})
        self.assertIn("Use see plus plus, see sharp or C.", said)


if __name__ == "__main__":
    unittest.main()
