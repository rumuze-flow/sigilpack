"""The body-versus-contract check: one mutation per rule, and the prose that must not trip it.

A rule that cannot fire is not evidence of safety, so each rule here is proved by
breaking the contract and requiring the failure. The last class runs the check over
every shipped entry, which is the only place a zero means something.
"""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from sigilpack import core, validate  # noqa: E402


class Recorder:
    def __init__(self):
        self.fails = []
        self.oks = 0

    def fail(self, scope, name, msg):
        self.fails.append(msg)

    def ok(self, scope, name):
        self.oks += 1


def entry(body, filesystem="read-write", network=False, packages=(), credentials=(), optional=()):
    contract = {
        "name": "probe",
        "permissions": {"filesystem": filesystem, "network": network,
                        "exec": [], "credentials": list(credentials)},
        "runtime": {"packages": list(packages), "optional": {"packages": list(optional)}},
    }
    return {"name": "probe", "plugin": None, "dir": ROOT, "body": body.encode(), "contract": contract}


def run(body, **kw):
    rec = Recorder()
    validate.check_body_contract(entry(body, **kw), rec)
    return rec


class Rules(unittest.TestCase):
    def test_network_false_and_a_fetch(self):
        rec = run("# t\n\nRun `curl https://example.com/x` and read the answer.\n")
        self.assertEqual(len(rec.fails), 1)
        self.assertIn("permissions.network is false", rec.fails[0])

    def test_network_true_allows_the_fetch(self):
        self.assertEqual(run("# t\n\nRun `curl https://example.com/x`.\n", network=True).fails, [])

    def test_undeclared_package(self):
        rec = run("# t\n\npip install requests\n")
        self.assertEqual(len(rec.fails), 1)
        self.assertIn("runtime does not declare it", rec.fails[0])

    def test_declared_package_passes(self):
        self.assertEqual(run("# t\n\npip install requests\n", packages=["requests>=2"]).fails, [])

    def test_optional_package_counts_as_declared(self):
        self.assertEqual(run("# t\n\npip install tesseract\n", optional=["tesseract"]).fails, [])

    def test_secret_read_without_credentials(self):
        rec = run("# t\n\nRead os.environ['API_KEY'] before you start.\n")
        self.assertTrue(rec.fails)
        self.assertIn("permissions.credentials is empty", rec.fails[0])

    def test_secret_read_with_credentials(self):
        self.assertEqual(run("# t\n\nRead os.environ['API_KEY'].\n", credentials=["API_KEY"]).fails, [])

    def test_path_write_under_read(self):
        rec = run("# t\n\nSave the review to `docs/security/review.md`.\n", filesystem="read")
        self.assertTrue(rec.fails)
        self.assertIn("permissions.filesystem is read", rec.fails[0])

    def test_path_write_under_none(self):
        self.assertTrue(run("# t\n\nWrite the report to ./out/report.md\n", filesystem="none").fails)

    def test_path_write_under_read_write(self):
        self.assertEqual(run("# t\n\nSave the review to `docs/security/review.md`.\n").fails, [])

    def test_prose_write_is_not_a_path(self):
        """The shipped entries say this and write no file; the rule must not fire."""
        for prose in ("**Write the matrix**: endpoint x risk, with verdict and evidence.",
                      "**Write findings as fixable units**: `file:line`, CWE ID, the fix.",
                      "**Write the triage table** and the one-line reason for each deferral.",
                      "**Write the assessment** in the same shape as the entry."):
            self.assertEqual(run("# t\n\n" + prose + "\n", filesystem="read").fails, [], prose)

    def test_a_url_in_sources_is_not_a_fetch(self):
        body = "# t\n\nRead the list.\n\n## Sources\n\n- OWASP — https://example.com/list — read 2026-12-09\n"
        self.assertEqual(run(body).fails, [])

    def test_the_check_counts_as_a_check(self):
        self.assertEqual(run("# t\n\nNothing to see.\n").oks, 1)


class Corpus(unittest.TestCase):
    def test_every_shipped_entry_agrees_with_its_own_contract(self):
        skills = core.load_skills()
        for plugin in core.load_plugins():
            skills += plugin["skills"]
        self.assertGreaterEqual(len(skills), 14, "the corpus did not load, so this proves nothing")
        bad = {}
        for skill in skills:
            rec = Recorder()
            validate.check_body_contract(skill, rec)
            if rec.fails:
                bad[skill["name"]] = rec.fails
        self.assertEqual(bad, {})


if __name__ == "__main__":
    unittest.main()
