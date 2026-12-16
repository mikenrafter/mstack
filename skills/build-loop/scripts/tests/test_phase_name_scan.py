"""Tests for build-loop/scripts/phase-name-scan."""
from __future__ import annotations

import importlib.machinery
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / "phase-name-scan"
MSTACK = SCRIPT.parents[3]


def _load_module():
    loader = importlib.machinery.SourceFileLoader("phase_name_scan_mod", str(SCRIPT))
    spec = importlib.util.spec_from_loader("phase_name_scan_mod", loader)
    mod = importlib.util.module_from_spec(spec)
    sys.modules["phase_name_scan_mod"] = mod
    loader.exec_module(mod)
    return mod


MOD = _load_module()


def _git(repo: Path, *args: str) -> str:
    return subprocess.check_output(
        ["git", "-C", str(repo), *args],
        text=True,
        stderr=subprocess.PIPE,
    )


def _init_repo(root: Path) -> Path:
    repo = root / "proj"
    repo.mkdir()
    _git(repo, "init", "-b", "main")
    _git(repo, "config", "user.name", "Test Author")
    _git(repo, "config", "user.email", "test@example.com")
    (repo / "README.md").write_text("# Sample project\n", encoding="utf-8")
    _git(repo, "add", "README.md")
    _git(repo, "commit", "-m", "initial commit")
    return repo


def _commit_file(repo: Path, rel_path: str, content: str, message: str) -> str:
    target = repo / rel_path
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(content, encoding="utf-8")
    _git(repo, "add", rel_path)
    _git(repo, "commit", "-m", message)
    return _git(repo, "rev-parse", "HEAD").strip()


def _run_scan(repo: Path, *extra: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, "-I", str(SCRIPT), "--repo", str(repo), *extra],
        capture_output=True,
        text=True,
    )


class PhaseNameScanFixturesTest(unittest.TestCase):
    def test_ordinary_code_and_ui_strings_produce_zero_hits(self):
        # WHY: false positives on everyday code identifiers and UI strings make
        # the scanner unusable on real product repositories.
        # catches: scanning non-comment code lines or ordinary UI strings
        with tempfile.TemporaryDirectory() as tmp:
            repo = _init_repo(Path(tmp))
            base = _git(repo, "rev-parse", "HEAD").strip()
            _commit_file(
                repo,
                "lib/ui/badge.dart",
                "\n".join([
                    "class BadgeWidget {",
                    "  final color = Colors.green;",
                    "  final greenBand = 42;",
                    "  final title = 'Pilot';",
                    "  final retryLabel = 'Retry round';",
                    "  final url = 'https://example.com/hardening/r3';",
                    "  int whole(double x) => x.round();",
                    "  double rounded(double x) => x.roundToDouble();",
                    "  // Sleep phase transitions across N1, N2, N3 stages.",
                    "  // P50 and P95 latencies stay under 20 ms.",
                    "  // WAL checkpoint and AWS S3 backup archive.",
                    "  // Workout interval timer banks round 1 on work flip.",
                    "  // Optical sensor uses red and IR channels.",
                    "}",
                ]) + "\n",
                "feat(ui): add badge widget and interval rounding",
            )
            proc = _run_scan(repo, "--base", base)
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
            self.assertEqual(proc.stdout.strip(), "")

    def test_flags_added_and_renamed_paths_and_comments_and_test_names(self):
        # WHY: process words and spec ids leak into test filenames, comments,
        # test descriptions across languages, and commit subjects.
        # catches: missing any of the three scanned surfaces (paths, comments/tests, commits)
        with tempfile.TemporaryDirectory() as tmp:
            repo = _init_repo(Path(tmp))
            base = _git(repo, "rev-parse", "HEAD").strip()
            _commit_file(
                repo,
                "test/battery_usage_hardening_test.dart",
                "\n".join([
                    "// Subsumes the RED-phase battery check (S1-S15).",
                    "void main() {",
                    "  test('S1 usable forecast', () {",
                    "    const label = 'Pilot';",
                    "  });",
                    "  testWidgets(",
                    "    'holdout battery view renders',",
                    "    (tester) async {},",
                    "  );",
                    "  group('S3 archive', () {});",
                    "}",
                ]) + "\n",
                "docs(battery): comment fixups (r3)",
            )
            _commit_file(
                repo,
                "tests/test_sync.py",
                "\n".join([
                    "def test_hardening_check():",
                    "    note = '# hardening inside string is not a comment'",
                    "    # review round check for Q-12",
                    "    assert note",
                ]) + "\n",
                "fix(step2): fence wipe (Sol r5 P2.5)",
            )
            _commit_file(
                repo,
                "src/lib.rs",
                "\n".join([
                    "/* step-back note for chunk A */",
                    "#[test]",
                    "fn slice_2_behavior() {}",
                ]) + "\n",
                "test(battery): oracle check (S1-S15)",
            )
            _commit_file(
                repo,
                "web/app.test.ts",
                "\n".join([
                    "describe('slice 4 checkout', () => {",
                    "  it('handles spec gate fallback', () => {});",
                    "});",
                ]) + "\n",
                "test(web): add checkout tests",
            )
            # Rename a clean file into a bad path
            _commit_file(repo, "test/plain_test.dart", "void main() {}\n", "test: plain")
            _git(repo, "mv", "test/plain_test.dart", "test/plain_hardening_test.dart")
            _git(repo, "commit", "-m", "chore: rename plain test")

            proc = _run_scan(repo, "--base", base, "--json")
            self.assertEqual(proc.returncode, 1, proc.stdout + proc.stderr)
            payload = json.loads(proc.stdout)
            hits = payload["hits"]

            path_hits = {h["path"] for h in hits if h["kind"] == "path"}
            self.assertIn("test/battery_usage_hardening_test.dart", path_hits)
            self.assertIn("test/plain_hardening_test.dart", path_hits)

            # UI string "Pilot" inside test body must NOT be flagged, nor "# hardening" string in Python.
            for h in hits:
                self.assertNotIn("const label = 'Pilot'", h["text"])
                self.assertNotIn("inside string is not a comment", h["text"])

            test_name_words = {(h["path"], h["word"]) for h in hits if h["kind"] == "test_name"}
            self.assertIn(("test/battery_usage_hardening_test.dart", "S1"), test_name_words)
            self.assertIn(("test/battery_usage_hardening_test.dart", "holdout"), test_name_words)
            self.assertIn(("test/battery_usage_hardening_test.dart", "S3"), test_name_words)
            self.assertIn(("tests/test_sync.py", "hardening"), test_name_words)
            self.assertIn(("src/lib.rs", "slice 2"), test_name_words)
            self.assertIn(("web/app.test.ts", "slice 4"), test_name_words)
            self.assertIn(("web/app.test.ts", "spec gate"), test_name_words)

            commit_words = {h["word"] for h in hits if h["kind"] == "commit"}
            self.assertTrue({"(r3)", "Sol", "r5", "P2.5", "S1-S15"}.issubset(commit_words), commit_words)

    def test_skips_test_phase_git_trailer(self):
        # WHY: build-loop/references/phases.md mandates `Test-Phase: red|green|white-box`
        # git trailers for `tq log record`; flagging them would break the loop itself.
        # catches: scanning Test-Phase: trailer lines as process-word leaks
        with tempfile.TemporaryDirectory() as tmp:
            repo = _init_repo(Path(tmp))
            base = _git(repo, "rev-parse", "HEAD").strip()
            _commit_file(
                repo,
                "lib/core.dart",
                "int add(int a, int b) => a + b;\n",
                "fix(core): preserve precision\n\nTest-Phase: review-fix\nTest-Phase: green\n",
            )
            proc = _run_scan(repo, "--base", base)
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)

    def test_commit_text_allows_process_words_but_not_spec_ids(self):
        # WHY: owner, 2026-12-16: "spec phases don't belong here, but process phases can be beneficial".
        # catches: flagging process words in commit messages, or letting spec ids through there.
        with tempfile.TemporaryDirectory() as tmp:
            repo = _init_repo(Path(tmp))
            base = _git(repo, "rev-parse", "HEAD").strip()
            _commit_file(repo, "lib/a.dart", "int a() => 1;\n",
                         "fix(core): hardening pass after review round 2 (green)\n")
            self.assertEqual(_run_scan(repo, "--base", base).returncode, 0)
            _commit_file(repo, "lib/b.dart", "int b() => 2;\n", "fix(core): close S4 from the ledger\n")
            proc = _run_scan(repo, "--base", base, "--json")
            self.assertEqual(proc.returncode, 1, proc.stdout)
            words = {h["word"] for h in json.loads(proc.stdout)["hits"] if h["kind"] == "commit"}
            self.assertEqual(words, {"S4"})

    def test_repo_lexicon_and_config_overrides(self):
        # WHY: projects that genuinely own a word (like `hardening` in metallurgy or
        # `pilot` in aviation) must be able to allow it via their own lexicon or
        # `.phase-name-scan` with zero friction.
        # catches: failing to load docs/lexicon.md, LEXICON.md, lexicon.md, or .phase-name-scan
        for lex_rel in ("docs/lexicon.md", "LEXICON.md", "lexicon.md"):
            with self.subTest(lexicon=lex_rel), tempfile.TemporaryDirectory() as tmp:
                repo = _init_repo(Path(tmp))
                base = _git(repo, "rev-parse", "HEAD").strip()
                _commit_file(
                    repo,
                    "lib/alloy.dart",
                    "// Steel hardening schedule.\nint heat() => 800;\n",
                    "feat: steel hardening curve",
                )
                # Before lexicon entry: must flag hardening.
                before = _run_scan(repo, "--base", base)
                self.assertEqual(before.returncode, 1)
                self.assertIn("hardening (process)", before.stdout)

                # Once defined in the repo's lexicon: becomes clean.
                _commit_file(
                    repo,
                    lex_rel,
                    "# Lexicon\n\n- **Hardening** — heat-treating steel alloy.\n",
                    "docs: define alloy terms",
                )
                after = _run_scan(repo, "--base", base)
                self.assertEqual(after.returncode, 0, after.stdout + after.stderr)

        # Now verify `.phase-name-scan` at repo root with # comments.
        with tempfile.TemporaryDirectory() as tmp:
            repo = _init_repo(Path(tmp))
            base = _git(repo, "rev-parse", "HEAD").strip()
            _commit_file(
                repo,
                "lib/ecg.dart",
                "// Check S2 state flag before append.\nint flag() => 1;\n",
                "feat: handle S2 state flag",
            )
            before = _run_scan(repo, "--base", base)
            self.assertEqual(before.returncode, 1)
            self.assertIn("S2 (spec)", before.stdout)

            _commit_file(
                repo,
                ".phase-name-scan",
                "# Hardware packet field names used in this repo\nS2  # ECG status byte\n",
                "chore: configure scanner exceptions",
            )
            after = _run_scan(repo, "--base", base)
            self.assertEqual(after.returncode, 0, after.stdout + after.stderr)

    def test_inline_allow_marker_requires_reason_and_cli_allow_regex(self):
        # WHY: every inline exception must explain why it is allowed; a bare marker
        # without a reason must not silence a hit.
        # catches: accepting `phase-name-scan: allow` with an empty reason
        with tempfile.TemporaryDirectory() as tmp:
            repo = _init_repo(Path(tmp))
            base = _git(repo, "rev-parse", "HEAD").strip()
            _commit_file(
                repo,
                "lib/notes.dart",
                "\n".join([
                    "// hardening note // phase-name-scan: allow metallurgy domain",
                    "// phase-name-scan: allow hardware packet field",
                    "// S2 packet bit stays set",
                    "// phase-name-scan: allow",
                    "// holdout without a reason must still fail",
                ]) + "\n",
                "feat: add notes",
            )
            proc = _run_scan(repo, "--base", base)
            self.assertEqual(proc.returncode, 1)
            lines = proc.stdout.strip().splitlines()
            self.assertEqual(len(lines), 1, lines)
            self.assertIn("holdout (process)", lines[0])

            # --allow regex suppresses the remaining hit.
            allowed = _run_scan(repo, "--base", base, "--allow", r"holdout")
            self.assertEqual(allowed.returncode, 0, allowed.stdout)

    def test_spec_file_adds_project_ids_from_markdown_and_json_ledger(self):
        # WHY: project-specific spec ids (like 8F or REQ-42 or ledger finding F9-1)
        # cannot be hard-coded in mstack and must load from `--spec <file>`.
        # catches: ignoring `--spec` or failing to parse markdown / JSON ledgers
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            repo = _init_repo(tmp_path)
            base = _git(repo, "rev-parse", "HEAD").strip()
            _commit_file(
                repo,
                "lib/feature.dart",
                "// Implements 8F and REQ-42 after F9-1.\nint x() => 1;\n",
                "feat: implement feature",
            )
            # Without --spec: none of 8F / REQ-42 / F9-1 are in the general shapes.
            clean = _run_scan(repo, "--base", base)
            self.assertEqual(clean.returncode, 0, clean.stdout)

            md_spec = tmp_path / "spec.md"
            md_spec.write_text("# Spec\n\n## 8F — Chart key row\n- **REQ-42**: show value\n", encoding="utf-8")
            ledger = tmp_path / "ledger.json"
            ledger.write_text(json.dumps({"rounds": [{"findings": [{"id": "F9-1"}]}]}), encoding="utf-8")

            flagged = _run_scan(repo, "--base", base, "--spec", str(md_spec), "--spec", str(ledger), "--json")
            self.assertEqual(flagged.returncode, 1)
            words = {h["word"] for h in json.loads(flagged.stdout)["hits"]}
            self.assertEqual(words, {"8F", "REQ-42", "F9-1"})

    def test_word_lists_derive_live_from_mstack_sources(self):
        # WHY: process words must stay current as mstack's build-loop, lexicon, and
        # review-ledger evolve, rather than relying only on a frozen list.
        # catches: hard-coding the word list instead of reading mstack files
        live = MOD.build_word_lists(skill_dir=MSTACK / "skills" / "build-loop", mstack_root=MSTACK)
        self.assertIn("hardening", live.process_standalone)
        self.assertIn("concern bar", live.process_standalone)
        self.assertIn("practice digest", live.process_standalone)
        self.assertIn("owner-ok", live.process_standalone)
        self.assertIn("implementation-check", live.review_ledger_verbs)
        self.assertIn("Sol", live.model_names)

        # Synthetic mstack tree with a brand-new lexicon ritual and review-ledger verb.
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "docs").mkdir()
            (root / "docs" / "lexicon.md").write_text(
                "# Lexicon\n\n## Rituals\n\n**Wobble check.** A synthetic test ritual.\n",
                encoding="utf-8",
            )
            scripts = root / "skills" / "build-loop" / "scripts"
            scripts.mkdir(parents=True)
            (scripts / "review-ledger").write_text(
                "def main(sub):\n    sub.add_parser('mega-audit')\n",
                encoding="utf-8",
            )
            derived = MOD.build_word_lists(skill_dir=root / "skills" / "build-loop", mstack_root=root)
            self.assertIn("wobble check", derived.process_standalone)
            self.assertIn("mega-audit", derived.process_standalone)
            self.assertIn("mega-audit", derived.review_ledger_verbs)

    def test_default_base_output_format_and_usage_errors(self):
        # WHY: callers depend on exit code 2 for usage errors, exit 1 for hits,
        # `path:line: <word> (<list>) <text>` formatting, and default merge-base lookup.
        # catches: wrong exit codes or output format drift
        with tempfile.TemporaryDirectory() as tmp:
            repo = _init_repo(Path(tmp))
            _git(repo, "checkout", "-b", "feature")
            _commit_file(repo, "lib/a.dart", "// nit cull cleanup\n", "chore: tidy")

            # Default --base resolves merge-base with main automatically.
            proc = _run_scan(repo)
            self.assertEqual(proc.returncode, 1)
            self.assertEqual(
                proc.stdout.strip(),
                "lib/a.dart:1: nit cull (process) // nit cull cleanup",
            )

            # Usage errors exit 2.
            self.assertEqual(_run_scan(repo, "--allow", "[unclosed").returncode, 2)
            self.assertEqual(_run_scan(repo, "--spec", str(Path(tmp) / "missing.md")).returncode, 2)
            self.assertEqual(_run_scan(repo, "--base", "no-such-ref").returncode, 2)
            self.assertEqual(_run_scan(repo, "main..HEAD", "--base", "main").returncode, 2)


if __name__ == "__main__":
    unittest.main()
