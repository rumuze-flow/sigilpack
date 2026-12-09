import json, os, sys, tempfile, unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sigilpack import validate


def failures(report):
    return [msg for row in report.rows.values() for msg in row["fail"]]


class HostVerification(unittest.TestCase):
    def mutated(self, change):
        """Write a copy of the file with one thing changed, and check it."""
        data = json.loads(validate.HOST_VERIFICATION.read_text(encoding="utf-8"))
        change(data)
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "host-verification.json")
            with open(path, "w", encoding="utf-8") as fh:
                json.dump(data, fh)
            report = validate.Report()
            validate.check_host_verification(report, path)
        return failures(report)

    def test_every_target_states_how_far_it_is_verified(self):
        report = validate.Report()
        validate.check_host_verification(report)
        self.assertEqual(report.failures, 0, failures(report))

    def test_a_target_missing_from_the_file_is_a_failure(self):
        def drop(data):
            data["targets"] = [t for t in data["targets"] if t["target"] != "codex"]

        self.assertTrue(any("codex" in msg for msg in self.mutated(drop)))

    def test_a_real_load_claim_has_to_say_real_load(self):
        def flip(data):
            data["targets"][0]["real_load"] = True

        self.assertTrue(any("disagree" in msg for msg in self.mutated(flip)))

    def test_a_target_that_hides_what_nobody_checked_is_a_failure(self):
        def empty(data):
            data["targets"][0]["not_checked"] = []

        self.assertTrue(any("nobody checked" in msg for msg in self.mutated(empty)))

    def test_a_source_that_is_not_a_url_is_a_failure(self):
        def unlink(data):
            data["targets"][0]["sources"] = ["the docs, somewhere"]

        self.assertTrue(any("not a URL" in msg for msg in self.mutated(unlink)))

    def test_nothing_claims_a_load_nobody_watched(self):
        # When a host really loads an entry, put the transcript in runs/, flip
        # that target to verified_by "real-load" with real_load true, and change
        # this test on purpose. Until then the honest status is the format only.
        data = json.loads(validate.HOST_VERIFICATION.read_text(encoding="utf-8"))
        claimed = [t["target"] for t in data["targets"] if t["verified_by"] != "documented-format"]
        self.assertFalse(claimed, f"{claimed} claim more than a documented-format check")


if __name__ == "__main__":
    unittest.main()
