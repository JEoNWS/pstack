"""Run: python -m unittest discover -s skills/create-unity-ci/scripts/test"""

import json
import os
import pathlib
import subprocess
import sys
import unittest

HERE = pathlib.Path(__file__).parent
SCRIPT = HERE.parent / "check_pr_format.py"
SETTINGS = {"PR_LANG": "ko", "PR_REQUIRED_HEADINGS": "Why,Verification"}


def run(title, body, **settings):
    env = {**os.environ, **SETTINGS, **settings, "PR_TITLE": title, "PR_BODY": body}
    return subprocess.run([sys.executable, str(SCRIPT)], env=env, capture_output=True, text=True, encoding="utf-8")


def run_fixture(name):
    pr = json.loads((HERE / name).read_text(encoding="utf-8"))
    return run(pr["title"], pr["body"])


KO_BODY = "## Why\n테스트가 깨지면 풀 리퀘스트에 실패 표시가 떠야 한다.\n\n## Verification\n- 로컬에서 한 번 돌려 통과했다.\n"


class OpenSeaPr2(unittest.TestCase):
    def test_original_fails_naming_every_problem(self):
        result = run_fixture("opensea-pr2-before.json")
        self.assertEqual(result.returncode, 1, result.stdout)
        self.assertIn("title has no scope", result.stdout)
        self.assertIn("`docs(<scope>): drop 3rd-edition leftovers from living docs`", result.stdout)
        self.assertIn("heading `## What` is not in the list", result.stdout)
        self.assertIn("heading `## Verification` is missing", result.stdout)
        self.assertIn("body is not written in `ko`", result.stdout)

    def test_fixed_passes(self):
        result = run_fixture("opensea-pr2-fixed.json")
        self.assertEqual(result.returncode, 0, result.stdout)
        self.assertEqual(result.stdout.strip(), "PR format: ok")


class Rules(unittest.TestCase):
    def test_unknown_type(self):
        self.assertIn("title type `feature`", run("feature(ci): add check", KO_BODY).stdout)

    def test_not_conventional(self):
        self.assertIn("is not `type(scope): subject`", run("Add a check", KO_BODY).stdout)

    def test_headings_out_of_order(self):
        body = "## Verification\n돌려 봤다.\n\n## Why\n이유가 있다.\n"
        self.assertIn("`## Why` is out of order", run("ci(pr): add check", body).stdout)

    def test_code_urls_and_headings_do_not_count_against_language(self):
        body = KO_BODY + "\n```\n## Not a heading\nlots of english code here and more english words\n```\n`english inline` https://example.com/english/words\n"
        self.assertEqual(run("ci(pr): add check", body).returncode, 0)

    def test_required_headings_come_from_settings(self):
        self.assertEqual(run("ci(pr): add check", "## Why\n이유만 쓴다.\n", PR_REQUIRED_HEADINGS="Why").returncode, 0)

    def test_bad_settings_stop_with_a_message(self):
        result = run("ci(pr): add check", KO_BODY, PR_LANG="kr")
        self.assertNotIn(result.returncode, (0, 1))
        self.assertIn("PR_LANG is `kr`", result.stderr)


if __name__ == "__main__":
    unittest.main()
