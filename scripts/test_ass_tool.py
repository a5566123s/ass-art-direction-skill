"""Run with python scripts/test_ass_tool.py. Set LIBASS_PATH if needed."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

TOOL = Path(__file__).resolve().with_name("ass_tool.py")
ASS = TOOL.parent.parent / "examples" / "anchor.ass"
GRID = ["--storage", "720x240", "--duration", "3", "--fps", "20"]


class Smoke(unittest.TestCase):
    def call(self, *args, code=0):
        p = subprocess.run([sys.executable, "-X", "utf8", TOOL, *args],
                           capture_output=True, encoding="utf8", errors="replace")
        self.assertEqual(p.returncode, code, p.stderr + p.stdout)
        return json.loads(p.stdout) if p.stdout else {}

    def test_commands(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            inp, out = root / "原 稿.ass", root / "精简.ass"
            raw = ASS.read_text("utf-8-sig")
            raw += "\nComment: 0,0:00:00.00,0:00:01.00,Text,,0,0,0,,保留,原注释\n"
            raw += (r"Dialogue: 3,0:00:00.00,0:00:01.00,Text,,0,0,0,,"
                    r"{\an7\pos(0,0)\clip(1,m 0 0 l 1 0 1 1 0 1)\p1}"
                    "m 100 100 l 130 100 130 130 100 130\n")
            inp.write_text(raw, "utf-8-sig")
            orig = inp.read_bytes()
            self.assertEqual(self.call("stats", inp)["events"], 8)
            first = self.call("compact", inp, "--deep", "-o", out, *GRID)
            self.assertLess(first["output_bytes"], len(orig))
            self.assertIn("保留,原注释", out.read_text("utf8"))
            self.assertEqual(first["events"], 7)
            self.assertEqual(inp.read_bytes(), orig)
            self.call("compact", inp, "-o", out, *GRID, code=2)
            same = self.call("verify", inp, out, *GRID, "--size", "720x240", "--size", "1440x480")
            self.assertEqual([r["different_frames"] for r in same["checks"]], [0, 0])
            shifted = root / "shifted.ass"
            shifted.write_text(raw.replace("pos(48,60)", "pos(85,60)"), "utf8")
            bad = self.call("verify", inp, shifted, *GRID, code=1)
            self.assertEqual(bad["checks"][0]["different_frames"], 60)
            report = root / "stats.json"
            result = self.call("bench", inp, out, *GRID, "--rounds", "2", "--report", report)
            self.assertEqual(result, json.loads(report.read_text("utf8")))
            self.assertEqual([len(r["runs"]) for r in result["bench"]], [2, 2])


if __name__ == "__main__":
    unittest.main()
