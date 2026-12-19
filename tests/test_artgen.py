import contextlib
import io
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from artgen import cli
from artgen.generators import attractor, flow, julia, lsys, truchet
from artgen.palettes import PALETTES, gradient


class PaletteTests(unittest.TestCase):
    def test_gradient(self):
        for name in PALETTES:
            g = gradient(name, 32)
            self.assertEqual(len(g), 32)
            self.assertTrue(all(len(c) == 3 for c in g))


class GeneratorTests(unittest.TestCase):
    def test_flow_not_empty(self):
        segs = flow.generate(width=320, height=320, count=40, steps=60, seed=1)
        self.assertGreater(len(segs), 10)

    def test_lsys_tree(self):
        segs = lsys.generate("X", {"X": "F+[[X]-X]-F[-FX]+X", "F": "FF"},
                             22.5, 4, "#000000", 400, 20)
        self.assertGreater(len(segs), 10)

    def test_truchet(self):
        segs = truchet.generate(grid=5, size=300, seed=7)
        self.assertEqual(len(segs), 5 * 5 * 2)

    def test_julia_pixels(self):
        buf = julia.generate_pixels(64, 64, *julia.DEFAULT_C, 20, "ink", "#0b0b12")
        self.assertEqual(len(buf), 64 * 64 * 3)
        self.assertGreater(len(set(buf)), 1)

    def test_attractor_pixels(self):
        buf = attractor.generate_pixels(64, 64, -1.4, 1.6, 1.0, 0.7, 20000,
                                        "ocean", "#0b0b12")
        self.assertEqual(len(buf), 64 * 64 * 3)
        self.assertGreater(len(set(buf)), 1)

    def test_cli_list(self):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            self.assertEqual(cli.main(["list"]), 0)
        for name in ("flow", "lsys", "julia", "attractor", "truchet"):
            self.assertIn(name, out.getvalue())


class CLITests(unittest.TestCase):
    def _run(self, *args):
        return subprocess.run(
            [sys.executable, "-m", "artgen", *args],
            cwd=str(ROOT),
            capture_output=True,
            text=True,
        )

    def test_flow_cli(self):
        with tempfile.TemporaryDirectory() as d:
            out = Path(d) / "flow.svg"
            r = self._run("flow", "--seed", "1", "--count", "20", "--steps", "20",
                          "--width", "200", "--height", "200", "-o", str(out))
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertIn("<path", out.read_text(encoding="utf-8"))

    def test_lsys_cli(self):
        with tempfile.TemporaryDirectory() as d:
            out = Path(d) / "tree.svg"
            r = self._run("lsys", "--rule", "X=F+[[X]-X]-F[-FX]+X",
                          "--rule", "F=FF", "--gen", "3", "-o", str(out))
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertIn("<path", out.read_text(encoding="utf-8"))

    def test_truchet_cli(self):
        with tempfile.TemporaryDirectory() as d:
            out = Path(d) / "t.svg"
            r = self._run("truchet", "--grid", "3", "--size", "180", "-o", str(out))
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertIn("<path", out.read_text(encoding="utf-8"))

    def test_julia_cli(self):
        with tempfile.TemporaryDirectory() as d:
            out = Path(d) / "j.png"
            r = self._run("julia", "--size", "32", "--iters", "10", "-o", str(out))
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertTrue(out.exists() and out.stat().st_size > 0)

    def test_attractor_cli(self):
        with tempfile.TemporaryDirectory() as d:
            out = Path(d) / "a.png"
            r = self._run("attractor", "--size", "32", "--points", "2000", "-o", str(out))
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertTrue(out.exists() and out.stat().st_size > 0)


if __name__ == "__main__":
    unittest.main()
