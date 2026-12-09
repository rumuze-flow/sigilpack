#!/usr/bin/env python3
"""install, uninstall and doctor, run the way a user runs them.

The three promises under test: a dry run writes nothing, an install reverses
exactly, and doctor says which entries cannot run here before a user finds out.
"""
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from sigilpack import core, hosts  # noqa: E402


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


def declared_packages_available():
    """The three packages pdf-documents declares as required."""
    return all(subprocess.run([sys.executable, "-c", f"import {m}"],
                              capture_output=True).returncode == 0
               for m in ("pypdf", "pdfplumber", "reportlab"))


def interpreter_only_path(where):
    """A directory holding nothing but python3, to run without the declared binaries."""
    bindir = Path(where) / "bin"
    bindir.mkdir()
    (bindir / "python3").symlink_to(shutil.which("python3") or sys.executable)
    return str(bindir)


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

    @unittest.skipUnless(declared_packages_available(), "pdf-documents needs pypdf, pdfplumber and reportlab")
    def test_an_optional_binary_does_not_skip_the_entry(self):
        # poppler and tesseract are declared optional, so their absence costs a
        # note and never the entry itself.
        path = interpreter_only_path(self.dir)
        proc = run(["install", "--target", "agents", "--entry", "pdf-documents"], self.dir, path=path)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("installed 1 entries", proc.stdout)
        self.assertIn("note  pdf-documents:", proc.stdout)
        self.assertIn("pdftoppm", proc.stdout)
        self.assertIn("tesseract", proc.stdout)
        self.assertIn("reduced form", proc.stdout)
        self.assertTrue((self.dir / ".agents" / "skills" / "pdf-documents" / "SKILL.md").is_file())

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


class RuntimeProbe(unittest.TestCase):
    """Required dependencies decide whether an entry runs; optional ones never do."""

    def contract(self, **runtime):
        base = {"interpreter": "python3", "packages": [], "system": [], "network": False,
                "notes": "a note long enough to pass the validator"}
        base.update(runtime)
        return {"runtime": base}

    def test_a_required_binary_and_an_optional_one_are_reported_separately(self):
        packages, binaries, optional = hosts.probe_runtime(
            self.contract(system=["definitely-not-here (required-tool)"],
                          optional={"system": ["also-not-here (optional-tool)"]}))
        self.assertEqual(packages, [])
        self.assertEqual(binaries, ["required-tool"])
        self.assertEqual(optional, ["optional-tool"])

    def test_a_required_package_and_an_optional_one_are_reported_separately(self):
        packages, binaries, optional = hosts.probe_runtime(
            self.contract(packages=["definitely-not-a-module>=1"],
                          optional={"packages": ["nor-this-one"]}))
        self.assertEqual(packages, ["definitely-not-a-module>=1"])
        self.assertEqual(binaries, [])
        self.assertEqual(optional, ["nor_this_one"])

    def test_nothing_declared_means_nothing_missing(self):
        self.assertEqual(hosts.probe_runtime(self.contract()), ([], [], []))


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

    @unittest.skipUnless(declared_packages_available(), "pdf-documents needs pypdf, pdfplumber and reportlab")
    def test_doctor_keeps_an_optional_dependency_in_the_yes_column(self):
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp) / ".claude").mkdir()
            proc = run(["doctor"], tmp, path=interpreter_only_path(tmp))
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        row = next(line for line in proc.stdout.splitlines() if line.startswith("pdf-documents"))
        self.assertIn("yes", row)
        self.assertIn("missing optional", row)
        self.assertIn("pdftoppm", row)

    def test_doctor_exit_code_agrees_with_its_table(self):
        # Whatever this machine has, doctor exits 1 only when a row says no.
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp) / ".claude").mkdir()
            proc = run(["doctor"], tmp)
        self.assertNotIn("Traceback", proc.stderr)
        rows = [line for line in proc.stdout.splitlines() if line.startswith("pdf-documents")]
        self.assertEqual(len(rows), 1, proc.stdout)
        self.assertEqual(proc.returncode, 1 if " no " in rows[0] else 0, proc.stdout)

    def test_install_skips_what_cannot_run_and_all_overrides_it(self):
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp) / ".claude").mkdir()
            proc = run(["install", "--dry-run"], tmp, isolated=True)
            self.assertIn("skip  pdf-documents: missing package", proc.stdout)
            self.assertIn("would install", proc.stdout)
            self.assertNotIn("skills/pdf-documents/", proc.stdout)
            proc = run(["install", "--dry-run", "--all"], tmp, isolated=True)
            self.assertIn("skills/pdf-documents/SKILL.md", proc.stdout)


class DoctorBodyContract(unittest.TestCase):
    """doctor refuses an entry whose body instructs what its contract does not declare."""

    def setUp(self):
        skills = core.all_skills(core.load_plugins())
        self.skill = next(s for s in skills
                          if not (s["contract"].get("runtime") or {}).get("packages")
                          and s["contract"]["permissions"].get("network") is False)

    def doctor(self, skill):
        out = io.StringIO()
        with tempfile.TemporaryDirectory() as tmp:
            args = SimpleNamespace(target=None, scope=None)
            with redirect_stdout(out):
                code = hosts.cmd_doctor(args, [skill], Path(tmp), Path(tmp))
        return code, out.getvalue()

    def test_doctor_exits_0_on_a_clean_entry(self):
        code, text = self.doctor(self.skill)
        self.assertEqual(code, 0, text)
        self.assertNotIn("contradicts its own contract", text)

    def test_doctor_exits_1_when_the_body_contradicts_the_contract(self):
        bad = dict(self.skill)
        bad["body"] = self.skill["body"] + b"\nRun curl https://example.com/thing and paste what it returns.\n"
        code, text = self.doctor(bad)
        self.assertEqual(code, 1, text)
        self.assertIn("entries whose body contradicts their own contract", text)
        self.assertIn("body line", text)
        self.assertIn("permissions.network is false", text)


if __name__ == "__main__":
    unittest.main(verbosity=2)
