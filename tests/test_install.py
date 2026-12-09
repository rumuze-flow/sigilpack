#!/usr/bin/env python3
"""install, uninstall and doctor, run the way a user runs them.

The three promises under test: a dry run writes nothing, an install reverses
exactly, and doctor says which entries cannot run here before a user finds out.
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def run(argv, cwd, isolated=False, path=None):
    env = dict(os.environ)
    env["PYTHONPATH"] = str(ROOT)
    env.pop("SIGILPACK_ROOT", None)
    if path is not None:
        env["PATH"] = path
    command = [sys.executable]
    if isolated:
        command.append("-S")  # an interpreter with no site-packages: declared packages look missing
    command += ["-m", "sigilpack"] + argv
    return subprocess.run(command, cwd=str(cwd), capture_output=True, text=True, env=env, timeout=120)


def pypdf_available():
    return subprocess.run([sys.executable, "-c", "import pypdf"], capture_output=True).returncode == 0


def pdf_entry_can_run():
    """pypdf and the two binaries the pdf entry declares, all of them here."""
    return pypdf_available() and all(shutil.which(b) for b in ("pdftoppm", "tesseract"))


class Install(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)
        (self.dir / ".claude").mkdir()

    def tearDown(self):
        self.tmp.cleanup()

    def test_dry_run_writes_nothing(self):
        proc = run(["install", "--dry-run"], self.dir)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("would install", proc.stdout)
        self.assertIn("no files written", proc.stdout)
        self.assertFalse((self.dir / ".claude" / "skills").exists())

    def test_install_then_uninstall_leaves_only_what_was_never_ours(self):
        proc = run(["install"], self.dir)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        skills = self.dir / ".claude" / "skills"
        self.assertTrue((skills / "threat-model" / "SKILL.md").is_file())
        manifest = json.loads((skills / ".sigilpack-install.json").read_text(encoding="utf-8"))
        self.assertTrue(manifest["entries"])
        self.assertEqual(manifest["target"], "claude-code")

        mine = skills / "my-own"
        mine.mkdir()
        (mine / "SKILL.md").write_text("mine\n", encoding="utf-8")

        proc = run(["uninstall"], self.dir)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertFalse((skills / "threat-model").exists())
        self.assertFalse((skills / ".sigilpack-install.json").exists())
        self.assertTrue((mine / "SKILL.md").is_file())

        proc = run(["uninstall"], self.dir)
        self.assertEqual(proc.returncode, 2)
        self.assertIn("did not install anything there", proc.stderr)

    def test_refuses_a_directory_it_did_not_create(self):
        # threat-model declares no runtime packages, so this test says the same
        # thing whatever happens to be installed on the machine running it.
        taken = self.dir / ".agents" / "skills" / "threat-model"
        taken.mkdir(parents=True)
        (taken / "SKILL.md").write_text("someone else's\n", encoding="utf-8")
        proc = run(["install", "--target", "agents", "--entry", "threat-model"], self.dir)
        self.assertEqual(proc.returncode, 2)
        self.assertIn("--force", proc.stderr)
        self.assertEqual((taken / "SKILL.md").read_text(encoding="utf-8"), "someone else's\n")
        proc = run(["install", "--target", "agents", "--entry", "threat-model", "--force"], self.dir)
        self.assertEqual(proc.returncode, 0, proc.stderr)

    def test_nothing_installable_here_exits_1_and_writes_nothing(self):
        proc = run(["install", "--target", "agents", "--entry", "pdf-documents"], self.dir, isolated=True)
        self.assertEqual(proc.returncode, 1, proc.stderr)
        self.assertIn("nothing to install", proc.stdout)
        self.assertIn("missing package", proc.stdout)
        self.assertFalse((self.dir / ".agents").exists())

    def test_no_host_and_no_target_is_a_usage_error(self):
        with tempfile.TemporaryDirectory() as empty:
            proc = run(["install"], empty)
        self.assertEqual(proc.returncode, 2)
        self.assertIn("--target", proc.stderr)
        self.assertNotIn("Traceback", proc.stderr)

    def test_exact_destination_with_dir(self):
        dest = self.dir / "anywhere" / "skills"
        proc = run(["install", "--dir", str(dest), "--entry", "threat-model"], self.dir)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertTrue((dest / "threat-model" / "SKILL.md").is_file())


class Doctor(unittest.TestCase):
    def test_doctor_exits_1_when_a_declared_package_is_missing(self):
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp) / ".claude").mkdir()
            proc = run(["doctor"], tmp, isolated=True)
        self.assertEqual(proc.returncode, 1, proc.stdout + proc.stderr)
        self.assertIn("missing package", proc.stdout)
        self.assertIn("pip install", proc.stdout)
        self.assertNotIn("Traceback", proc.stderr)

    @unittest.skipUnless(pdf_entry_can_run(), "the pdf entry needs pypdf, pdftoppm and tesseract")
    def test_doctor_exits_0_when_every_entry_can_run(self):
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp) / ".claude").mkdir()
            proc = run(["doctor"], tmp)
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertIn("every one of the", proc.stdout)

    def test_doctor_names_a_missing_binary(self):
        # A PATH holding nothing but the interpreter: the binaries the entries
        # declare are all gone, whatever this machine happens to have.
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp) / ".claude").mkdir()
            bindir = Path(tmp) / "bin"
            bindir.mkdir()
            interpreter = shutil.which("python3") or sys.executable
            (bindir / "python3").symlink_to(interpreter)
            proc = run(["doctor"], tmp, path=str(bindir))
        self.assertEqual(proc.returncode, 1, proc.stdout + proc.stderr)
        self.assertIn("missing binary pdftoppm", proc.stdout)
        self.assertIn("cannot run on this machine", proc.stdout)
        self.assertNotIn("Traceback", proc.stderr)

    def test_install_skips_what_cannot_run_and_all_overrides_it(self):
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp) / ".claude").mkdir()
            proc = run(["install", "--dry-run"], tmp, isolated=True)
            self.assertIn("skip  pdf-documents: missing package", proc.stdout)
            self.assertIn("would install", proc.stdout)
            self.assertNotIn("skills/pdf-documents/", proc.stdout)
            proc = run(["install", "--dry-run", "--all"], tmp, isolated=True)
            self.assertIn("skills/pdf-documents/SKILL.md", proc.stdout)


if __name__ == "__main__":
    unittest.main(verbosity=2)
