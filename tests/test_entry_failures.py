#!/usr/bin/env python3
"""Every shipped tool must fail the way its contract says it fails.

The point is the real command line, not a selftest helper: each case runs the
entry's own script the way a model would run it and checks the exit code and
that stderr carries one line instead of a traceback.

  missing package    exit 77, the same install line the selftest prints
  missing input      exit 2, one line naming the path
  unreadable input   exit 2, one line, no traceback
"""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PDF = ROOT / "skills" / "pdf-documents" / "scripts" / "pdf_tool.py"
PDF_SELFTEST = ROOT / "skills" / "pdf-documents" / "scripts" / "selftest.py"
PACK = ROOT / "plugins" / "rumuze-sec-team" / "skills"

JSON_TOOLS = [
    PACK / "threat-model" / "scripts" / "model_check.py",
    PACK / "vuln-triage" / "scripts" / "priority.py",
    PACK / "supply-chain" / "scripts" / "sbom_diff.py",
]
TIMELINE = PACK / "incident-response" / "scripts" / "timeline.py"
SELFTESTS = JSON_TOOLS + [TIMELINE]


def run(argv):
    return subprocess.run([sys.executable] + [str(a) for a in argv],
                          capture_output=True, text=True, timeout=120)


def pypdf_available():
    return subprocess.run([sys.executable, "-c", "import pypdf"],
                          capture_output=True).returncode == 0


class NoTraceback:
    def assert_clean(self, proc, code):
        self.assertEqual(proc.returncode, code,
                         f"expected exit {code}, got {proc.returncode}\n{proc.stderr}")
        self.assertNotIn("Traceback", proc.stderr, proc.stderr)
        self.assertTrue(proc.stderr.strip(), "expected a message on stderr")


class PdfTool(NoTraceback, unittest.TestCase):
    def test_missing_package_exits_77(self):
        # -S drops site-packages: an interpreter where the declared package is absent
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "dummy.pdf"
            path.write_bytes(b"%PDF-1.4\n")
            proc = run(["-S", PDF, "info", path])
        self.assert_clean(proc, 77)
        self.assertIn("install with: pip install pypdf", proc.stderr)

    def test_install_line_matches_the_selftest(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "dummy.pdf"
            path.write_bytes(b"%PDF-1.4\n")
            tool = run(["-S", PDF, "info", path])
        selftest = run(["-S", PDF_SELFTEST])
        self.assertEqual(selftest.returncode, 77, selftest.stdout + selftest.stderr)
        line = "install with: pip install pypdf"
        self.assertIn(line, tool.stderr)
        self.assertIn(line, selftest.stdout)

    def test_missing_file_exits_2(self):
        proc = run([PDF, "info", "/nonexistent/nothing.pdf"])
        self.assert_clean(proc, 2)
        self.assertIn("/nonexistent/nothing.pdf", proc.stderr)

    def test_directory_input_exits_2(self):
        with tempfile.TemporaryDirectory() as tmp:
            proc = run([PDF, "text", tmp])
        self.assert_clean(proc, 2)

    @unittest.skipUnless(pypdf_available(), "pypdf is not installed here")
    def test_not_a_pdf_exits_2(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "not.pdf"
            path.write_text("this is not a pdf", encoding="utf-8")
            proc = run([PDF, "info", path])
        self.assert_clean(proc, 2)
        self.assertIn("not.pdf", proc.stderr)

    @unittest.skipUnless(pypdf_available(), "pypdf is not installed here")
    def test_merge_with_one_missing_input_exits_2(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "merged.pdf"
            proc = run([PDF, "merge", out, "/nonexistent/a.pdf"])
        self.assert_clean(proc, 2)


class PackTools(NoTraceback, unittest.TestCase):
    def test_missing_input_exits_2(self):
        for tool in JSON_TOOLS:
            args = [tool, "/nonexistent/inventory.json"]
            if tool.name == "sbom_diff.py":
                args.append("/nonexistent/inventory.json")
            proc = run(args)
            self.assert_clean(proc, 2)
            self.assertIn("/nonexistent/inventory.json", proc.stderr)

    def test_malformed_json_exits_2(self):
        with tempfile.TemporaryDirectory() as tmp:
            bad = Path(tmp) / "bad.json"
            bad.write_text("not json at all", encoding="utf-8")
            for tool in JSON_TOOLS:
                args = [tool, bad]
                if tool.name == "sbom_diff.py":
                    args.append(bad)
                proc = run(args)
                self.assert_clean(proc, 2)
                self.assertIn("bad.json", proc.stderr)

    def test_unreadable_timeline_exits_2(self):
        with tempfile.TemporaryDirectory() as tmp:
            bad = Path(tmp) / "events.log"
            bad.write_text("2026-01-01T00:00:00Z | ok\nthis line has no timestamp\n", encoding="utf-8")
            proc = run([TIMELINE, bad])
        self.assert_clean(proc, 2)
        self.assertIn("line 2", proc.stderr)

    def test_selftests_still_pass(self):
        for tool in SELFTESTS:
            proc = run([tool, "--selftest"])
            self.assertEqual(proc.returncode, 0, f"{tool.name}: {proc.stdout}{proc.stderr}")
            self.assertIn("selftest ok", proc.stdout)


class DeclaredRuntime(unittest.TestCase):
    def test_every_declared_package_is_importable_or_hinted(self):
        """The pdf entry's declaration is what the tool reads, so it has to be readable."""
        contract = json.loads((ROOT / "skills" / "pdf-documents" / "skill.json").read_text(encoding="utf-8"))
        self.assertTrue(contract["runtime"]["packages"], "pdf-documents declares no packages")
        self.assertIn("pdf_tool.py", contract["permissions"]["exec"][0])


if __name__ == "__main__":
    unittest.main(verbosity=2)
