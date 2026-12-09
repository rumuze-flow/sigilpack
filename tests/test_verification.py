import json, os, sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sigilpack import validate


def failures(report):
    return [msg for row in report.rows.values() for msg in row["fail"]]


def test_every_target_states_how_far_it_is_verified():
    report = validate.Report()
    validate.check_host_verification(report)
    assert report.failures == 0, failures(report)


def test_a_target_missing_from_the_file_is_a_failure(tmp_path):
    data = json.loads(validate.HOST_VERIFICATION.read_text(encoding="utf-8"))
    data["targets"] = [t for t in data["targets"] if t["target"] != "codex"]
    path = tmp_path / "host-verification.json"
    path.write_text(json.dumps(data), encoding="utf-8")
    report = validate.Report()
    validate.check_host_verification(report, path)
    assert any("codex" in msg for msg in failures(report)), failures(report)


def test_a_real_load_claim_has_to_say_real_load(tmp_path):
    data = json.loads(validate.HOST_VERIFICATION.read_text(encoding="utf-8"))
    data["targets"][0]["real_load"] = True
    path = tmp_path / "host-verification.json"
    path.write_text(json.dumps(data), encoding="utf-8")
    report = validate.Report()
    validate.check_host_verification(report, path)
    assert any("disagree" in msg for msg in failures(report)), failures(report)


def test_a_target_that_hides_what_nobody_checked_is_a_failure(tmp_path):
    data = json.loads(validate.HOST_VERIFICATION.read_text(encoding="utf-8"))
    data["targets"][0]["not_checked"] = []
    path = tmp_path / "host-verification.json"
    path.write_text(json.dumps(data), encoding="utf-8")
    report = validate.Report()
    validate.check_host_verification(report, path)
    assert any("nobody checked" in msg for msg in failures(report)), failures(report)


def test_nothing_claims_a_load_nobody_watched():
    # When a host really loads an entry, put the transcript in runs/, flip that
    # target to verified_by "real-load" with real_load true, and change this test
    # on purpose. Until then the honest status is the documented format only.
    data = json.loads(validate.HOST_VERIFICATION.read_text(encoding="utf-8"))
    claimed = [t["target"] for t in data["targets"] if t["verified_by"] != "documented-format"]
    assert not claimed, (
        f"{claimed} claim more than a documented-format check; a real load needs a transcript in runs/"
    )
