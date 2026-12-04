"""check.py must fail, not skip, when Biome is missing: CI always runs it, so a local skip hides a red build.

Found by the 2026-12-04 agent-text ablation: 6 of 9 runs on one task broke web formatting, and 8 of the 12 runs
that ran check.py ended with Biome failing after "SKIP web format and lint", because fresh checkouts had no savia/node_modules.

  python -m unittest discover -s savia/tests -p "test_check_web_format.py"
"""
import contextlib
import io
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import check  # noqa: E402


class WebFormatTest(unittest.TestCase):
    def test_missing_biome_fails(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                ok = check.web_format_and_lint(Path(tmp))
        self.assertFalse(ok)
        self.assertTrue(out.getvalue().startswith("FAIL"), out.getvalue())
        self.assertIn("npm ci", out.getvalue())


if __name__ == "__main__":
    unittest.main()
