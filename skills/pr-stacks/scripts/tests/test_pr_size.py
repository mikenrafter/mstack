"""pr-size against a throwaway git repo."""
import os
from pathlib import Path
import subprocess
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parent.parent / "pr-size"


class PrSize(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.repo = Path(self.dir.name)
        self.env = dict(os.environ, XDG_STATE_HOME=str(self.repo / ".state"),
                        GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@t", GIT_COMMITTER_NAME="t",
                        GIT_COMMITTER_EMAIL="t@t")
        self.git("init", "-q", "-b", "main")
        (self.repo / "a.txt").write_text("x\n")
        self.git("add", ".")
        self.git("commit", "-qm", "base")

    def tearDown(self):
        self.dir.cleanup()

    def git(self, *args):
        subprocess.run(["git", *args], cwd=self.repo, env=self.env, check=True)

    def commit(self, name, lines):
        (self.repo / name).write_text("y\n" * lines)
        self.git("add", ".")
        self.git("commit", "-qm", name)

    def check(self, *extra):
        return subprocess.run(["python3", "-I", str(SCRIPT), "check", "--base", "main~1", *extra],
                              cwd=self.repo, env=self.env, capture_output=True, text=True)

    def test_lockfiles_do_not_count(self):
        # WHY: CLAIM(size-count); a dependency bump must not force a stack.
        # catches: summing every numstat row.
        self.commit("Cargo.lock", 9000)
        self.assertEqual(self.check().returncode, 0)

    def test_over_limit_fails_unless_a_stack_plan_is_given(self):
        self.commit("big.rs", 4001)
        self.assertEqual(self.check().returncode, 1)
        spec = self.repo / "spec.md"
        spec.write_text("# Spec\n\n## Stack\n1. [two-way] x\n")
        self.assertEqual(self.check("--plan", str(spec)).returncode, 0)

    def test_exactly_at_limit_passes(self):
        self.commit("edge.rs", 4000)
        self.assertEqual(self.check().returncode, 0)

    def test_fixture_data_and_mutant_patches_do_not_count_but_test_code_does(self):
        # WHY: the owner excludes fixture data and mutant patch data (2026-12-16).
        # catches: counting test/support JSON or mutant patches, excluding test code,
        # or excluding data and patches outside test and mutant directories.
        cases = [
            ("test/support/readings.json", 0), ("test/fixtures/run.csv", 0),
            ("mutants/fade.patch", 0), ("test/mutants/count.diff", 0),
            ("test/battery_test.dart", 1), ("data/observations.json", 1),
            ("nix/fix-build.patch", 1),
        ]
        for path, exit_code in cases:
            with self.subTest(path=path):
                (self.repo / "feature.dart").write_text("code\n" * 3900)
                target = self.repo / path
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_text("row\n" * 700)
                self.git("add", ".")
                self.git("commit", "-qm", "fixture boundary")
                try:
                    result = self.check()
                    self.assertEqual(result.returncode, exit_code, path + result.stdout)
                finally:
                    self.git("rm", "-rq", "feature.dart", path)
                    self.git("commit", "-qm", "reset")

    def test_translation_catalogs_do_not_count_but_runtime_code_does(self):
        # WHY: the owner excludes catalog churn from the split cap, not UI code.
        # catches: counting ARB rows, excluding all l10n files, or ignoring JSON everywhere.
        cases = [
            ("lib/l10n/app_en.arb", 3900, 700, 3900, 0),
            ("lib/l10n/app_en.arb", 4100, 500, 4100, 1),
            ("locales/fr.json", 3900, 700, 3900, 0),
            ("res/values-fr/strings.xml", 3900, 700, 3900, 0),
            ("lib/l10n/runtime.dart", 3900, 700, 4600, 1),
            ("data/observations.json", 3900, 700, 4600, 1),
        ]
        for path, code, catalog, counted, exit_code in cases:
            with self.subTest(path=path, code=code):
                base = subprocess.check_output(
                    ["git", "rev-parse", "HEAD"], cwd=self.repo, env=self.env, text=True
                ).strip()
                (self.repo / "feature.dart").write_text("code\n" * code)
                target = self.repo / path
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_text("translation\n" * catalog)
                self.git("add", ".")
                self.git("commit", "-qm", "catalog boundary")
                try:
                    result = self.check()
                    self.assertEqual(result.returncode, exit_code, result.stdout + result.stderr)
                    self.assertIn(f"{counted} changed lines, limit 4000:", result.stdout)
                finally:
                    self.git("reset", "--hard", "-q", base)


if __name__ == "__main__":
    unittest.main()
