"""The pack README's cost block is computed by check_pack.py, not typed.

A table that is typed by hand drifts the moment a body changes, and a stale
number is worse than no number: it reads as measured. These tests hold the
block to the files, and prove the check fails when a number moves.
"""
import importlib.util
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location(
    "check_pack", ROOT / "plugins" / "rumuze-sec-team" / "check_pack.py")
check_pack = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(check_pack)


class CostBlock(unittest.TestCase):
    def setUp(self):
        self.rows = check_pack.pack_rows()
        self.text = check_pack.README.read_text(encoding="utf-8")

    def test_the_readme_block_matches_the_files(self):
        self.assertTrue(self.rows, "no rows read from the pack")
        self.assertEqual(check_pack.cost_problems(self.rows), [])

    def test_a_changed_token_count_is_caught(self):
        first_row = check_pack.render_cost_section(self.rows).splitlines()[4]
        tokens = str(self.rows[0]["tokens"])
        self.assertIn(tokens, first_row)
        broken = self.text.replace(first_row, first_row.replace(tokens, str(int(tokens) + 1)))
        self.assertNotEqual(broken, self.text, "the row was not in the README, so the mutation proved nothing")
        problems = check_pack.cost_problems(self.rows, broken)
        self.assertTrue(problems)
        self.assertIn("does not match the files", problems[0])

    def test_a_missing_block_is_caught(self):
        problems = check_pack.cost_problems(self.rows, "# a README with no cost block\n")
        self.assertTrue(problems)
        self.assertIn("no cost block", problems[0])

    def test_the_block_states_its_divisor(self):
        block = check_pack.render_cost_section(self.rows)
        self.assertIn(f"Tokens (/{check_pack.PER_TOKEN})", block)
        self.assertIn(f"{check_pack.PER_TOKEN} characters per token", block)


if __name__ == "__main__":
    unittest.main()
