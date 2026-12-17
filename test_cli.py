import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import demo


class TestCLI(unittest.TestCase):
    def setUp(self):
        work = tempfile.TemporaryDirectory()
        self.addCleanup(work.cleanup)
        self.root = Path(work.name)
        demo.build(self.root)

    def cli(self, *args, status=0):
        result = subprocess.run(
            [
                sys.executable,
                str(Path(__file__).with_name("casepath.py").resolve()),
                *args,
            ],
            check=False,
            cwd=self.root,
            capture_output=True,
            text=True,
            timeout=15,
        )
        self.assertEqual(result.returncode, status, result.stderr + result.stdout)
        if status == 2:
            self.assertNotIn("Traceback", result.stderr)
            return result.stderr
        return json.loads(result.stdout)

    def test_suggest(self):
        data = self.cli(".", status=1)
        self.assertEqual(len(data["issues"]), 2)
        self.assertEqual(data["issues"][0]["actual"], "Notes/Sea Grass.md")

    def test_ambiguous(self):
        (self.root / "Sea Grass.md").write_text("another")
        data = self.cli(".", status=1)
        self.assertEqual(data["issues"][-1]["problem"], "ambiguous")

    def test_nonlinks(self):
        (self.root / "Readme.md").write_text(
            "~~~\n[[Missing]]\n~~~\n[link](https://example.org)\n[[Sea Grass#Hello]]"
        )
        self.assertEqual(self.cli(".")["checked"], 1)

    def test_outside(self):
        (self.root / "Readme.md").write_text("[see](../outside)\n[[missing]]")
        data = self.cli(".", status=1)
        self.assertEqual(
            [i["problem"] for i in data["issues"]], ["outside root", "not found"]
        )

    def test_bad_arguments(self):
        self.cli(status=2)

    def test_image_case(self):
        (self.root / "Cover.png").write_bytes(b"")
        (self.root / "Readme.md").write_text("![Cover](cover.png)")
        data = self.cli(".", status=1)
        self.assertEqual(data["issues"][0]["actual"], "Cover.png")
