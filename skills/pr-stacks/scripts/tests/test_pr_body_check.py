import subprocess
import tempfile
import unittest
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[4] / "tests"))
from cli_support import run_cli

SCRIPT = Path(__file__).resolve().parents[1] / "pr-body-check"
HINT = "<details><summary>Hint</summary>Read the parser.</details>"
ANSWER = "<details><summary>Answer</summary>It reads Markdown.</details>"
QUESTION = "<details><summary>What does it read?</summary>" + HINT + ANSWER + "</details>"
REVIEW = "<details><summary>Review check (10 questions, 30 points)</summary>\n"
REVIEW += "\n".join([QUESTION] * 10) + "\n</details>\n"
JOURNEY = "<details><summary>Journey</summary>\nThe missing sections prompted this check.\n</details>\n"
SIZE = """<details><summary>Change size</summary>

| Area | Files |
| --- | --- |
| Total | 2 |
</details>
"""
TESTS = "<details><summary>Tests</summary>\nRan two tests.\n</details>\n"
PROVENANCE = """<details><summary>Provenance</summary>

- Implemented by OpenAI GPT-6.1 Sol (reasoning effort high): the parser and its tests.
- Review round 1: Anthropic Claude Opus 5.5 (effort high). Verdict APPROVE; scores correctness 9.
</details>
"""
FIXTURES = Path(__file__).resolve().parent / "fixtures" / "provenance"
IMPLEMENTATION_MISSING = ("Provenance needs an implementation round naming vendor, model and effort"
                          " (e.g. Implemented by OpenAI GPT-6.1 Sol (reasoning effort high)).\n")
REVIEW_MISSING = ("Provenance needs a review round naming vendor, model, effort and verdict"
                  " (e.g. Review round 1: Anthropic Claude Opus 5.5 (effort high). Verdict CHANGES).\n")
MEDIA = "<details><summary>Media</summary>\n![Preview](preview.png)\n</details>\n"
BODY = """Door: two-way (revert the script)
Blast radius: build (checks PR text)

## What it does
Checks the PR body.

Missing sections were reaching reviewers.

**How we got here.** A PR lacked its change breakdown.

### WHY THIS DOOR
Reverting removes the check. It touches no stored data.

**Known limits** Template checks match heading names. checker.py:20

""" + REVIEW + JOURNEY + SIZE + TESTS


class PrBodyCheckTests(unittest.TestCase):
    def assert_check(self, body, expected="ok\n", flags=(), files=None):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            path = root / "body.md"
            path.write_text(body)
            for name, content in (files or {}).items():
                project_file = root / name
                project_file.parent.mkdir(parents=True, exist_ok=True)
                project_file.write_text(content)
            runner = subprocess.run if self._testMethodName in {"test_complete_body", "test_draft_reason"} else run_cli
            result = runner(
                [str(SCRIPT), str(path), "--repo", directory, *flags],
                capture_output=True, text=True, check=False,
            )
        self.assertEqual((result.returncode, result.stdout, result.stderr),
                         (0 if expected == "ok\n" else 1, expected, ""))

    def test_complete_body(self):
        # why: accept the documented heading styles and flag-dependent sections.
        # catches: requiring every section to use a Markdown heading.
        self.assert_check(BODY)
        self.assert_check("Draft while CI runs.\n" + BODY.replace(REVIEW, MEDIA + REVIEW)
                          + PROVENANCE, flags=("--draft", "--ui", "--provenance"))

    def test_open_sections(self):
        # why: each required open section must produce its own diagnostic.
        # catches: accepting labels without glosses or a summary without a why.
        cases = [
            ("Door: two-way (revert the script)", "Door: two-way", "Door needs one-way or two-way and a gloss."),
            ("Blast radius: build (checks PR text)", "Blast radius: build ()", "Blast radius needs a category and a gloss."),
            ("## What it does\nChecks the PR body.\n\nMissing sections were reaching reviewers.\n", "", "Missing What it does."),
            ("\nMissing sections were reaching reviewers.\n", "", "What it does needs a why."),
            ("**How we got here.** A PR lacked its change breakdown.", "", "Missing How we got here."),
            ("### WHY THIS DOOR\nReverting removes the check. It touches no stored data.", "", "Missing Why this door."),
            ("**Known limits** Template checks match heading names. checker.py:20", "", "Missing Known limits."),
        ]
        for original, replacement, message in cases:
            with self.subTest(message=message):
                self.assert_check(BODY.replace(original, replacement), message + "\n")

    def test_collapsed_sections(self):
        # why: a heading or loose Hint and Answer labels cannot stand in for the details hierarchy.
        # catches: counting nested answers globally or overlooking section order.
        cases = [
            (REVIEW, "## Review check\n", "Missing collapsed Review check."),
            (QUESTION, "", "Review check needs exactly 10 questions."),
            (QUESTION, QUESTION + QUESTION, "Review check needs exactly 10 questions."),
            (HINT, "", "Review check question 1 needs Hint and Answer siblings."),
            (ANSWER, "", "Review check question 1 needs Hint and Answer siblings."),
            (HINT + ANSWER, HINT.replace("</details>", ANSWER + "</details>"),
             "Review check question 1 needs Hint and Answer siblings."),
            (JOURNEY, "", "Missing collapsed Journey."),
            (SIZE, "", "Missing collapsed Change size."),
            (SIZE, SIZE.replace("| Total | 2 |", "Total: 2"), "Change size needs a table with a total row."),
            (TESTS, "", "Missing collapsed Tests."),
            (JOURNEY + SIZE, SIZE + JOURNEY, "Collapsed sections are out of order."),
        ]
        for original, replacement, message in cases:
            with self.subTest(message=message, replacement=replacement):
                self.assert_check(BODY.replace(original, replacement, 1), message + "\n")

    def test_provenance(self):
        # why: the flag and repository guidance independently require Provenance.
        # catches: checking the flag alone or finding AI inside an unrelated word.
        message = "Missing collapsed Provenance.\n"
        self.assert_check(BODY, message, flags=("--provenance",))
        self.assert_check(BODY, message, files={"CONTRIBUTING.md": "Disclose AI assistance."})
        self.assert_check(BODY, files={"CONTRIBUTING.md": "Explain your changes."})

    def test_landed_provenance_lists_rounds(self):
        # why: owner, 2026-12-19: the one-sentence Provenance on #1211-#1216 passed this check; #754 is the model.
        # catches: accepting "AI assistance" with no rounds, or rejecting the round lists the owner landed
        # (#754's list, #657's table, the rebuilt #1211-#1216 blocks).
        passing = sorted((FIXTURES / "pass").glob("*.md"))
        failing = sorted((FIXTURES / "fail").glob("*.md"))
        self.assertEqual((len(passing), len(failing)), (8, 6))
        for fixture in passing:
            with self.subTest(fixture=fixture.name):
                self.assert_check(BODY + fixture.read_text(), flags=("--provenance",))
        for fixture in failing:
            with self.subTest(fixture=fixture.name):
                self.assert_check(BODY + fixture.read_text(), IMPLEMENTATION_MISSING + REVIEW_MISSING,
                                  flags=("--provenance",))
                # Written where no Provenance is required, it is still checked.
                self.assert_check(BODY + fixture.read_text(), IMPLEMENTATION_MISSING + REVIEW_MISSING)

    def test_provenance_round_fields(self):
        # why: each round names a vendor and versioned model, an effort (or "effort not recorded"),
        # and each review round its verdict; a role word ("Sol") is not a model.
        # catches: a bare role name passing as a model, a review round with no verdict or effort,
        # an unrecorded effort refused, or a note that mentions a round held to a round's fields.
        implemented = "- Implemented by OpenAI GPT-6.1 Sol (reasoning effort high): the parser and its tests."
        reviewed = "- Review round 1: Anthropic Claude Opus 5.5 (effort high). Verdict APPROVE; scores correctness 9."
        cases = [
            (implemented, "- Implemented by Sol (reasoning effort high): the parser and its tests.",
             IMPLEMENTATION_MISSING + "Provenance round 'Implemented by Sol (reasoning effort high)' needs vendor and model.\n"),
            (implemented, "- Implemented by OpenAI GPT-6.1 Sol: the parser and its tests.", IMPLEMENTATION_MISSING),
            (reviewed, "- Review round 1: Anthropic Claude Opus 5.5 (effort high). Scores correctness 9.",
             REVIEW_MISSING + "Provenance round 'Review round 1' needs verdict.\n"),
            (reviewed, "- Review round 1: Anthropic Claude Opus 5.5. Verdict APPROVE.",
             REVIEW_MISSING + "Provenance round 'Review round 1' needs effort (or effort not recorded).\n"),
            (reviewed, reviewed + "\n- Recheck 1: Opus. Verdict APPROVE.",
             "Provenance round 'Recheck 1' needs vendor and model and effort (or effort not recorded).\n"),
            (reviewed, "- Review round 1: Anthropic Claude Opus 5.5 (effort not recorded). Verdict CHANGES.", ""),
            (implemented + "\n" + reviewed,
             "- Implemented and reviewed by OpenAI GPT-6.1 Sol (reasoning effort high). Verdict APPROVE.",
             REVIEW_MISSING),
            (reviewed, reviewed + "\n- Review round 1, findings that predate it: two are deferred.", ""),
            (implemented + "\n" + reviewed,
             "| Round | Model | Verdict |\n| --- | --- | --- |\n"
             "| Implementation | OpenAI GPT-6.1 Sol, high reasoning | |\n"
             "| Review round 1 | Anthropic Claude Opus 5.5 (effort high) | ready |\n", ""),
        ]
        for original, replacement, message in cases:
            with self.subTest(replacement=replacement):
                self.assert_check(BODY + PROVENANCE.replace(original, replacement), message or "ok\n",
                                  flags=("--provenance",))

    def test_media(self):
        # why: a UI PR needs a link in its Media section.
        # catches: accepting a filename in prose as a media link.
        self.assert_check(BODY, "Missing collapsed Media.\n", flags=("--ui",))
        self.assert_check(BODY.replace(REVIEW, MEDIA.replace("![Preview](preview.png)", "preview.png") + REVIEW),
                          "Media needs an image or video link.\n", flags=("--ui",))

    def test_draft_reason(self):
        # why: the first line must explain the draft.
        # catches: accepting a bare Draft label or searching later lines.
        for body in (BODY, "Draft\n" + BODY, BODY + "\nDraft while CI runs.\n"):
            with self.subTest(first_line=body.splitlines()[0]):
                self.assert_check(body, "First line needs a draft reason.\n", flags=("--draft",))

    def test_template(self):
        # why: the project can require both headings and checklist items.
        # catches: literal heading comparison, requiring unchecked state, or ignoring directory templates.
        files = {
            ".github/PULL_REQUEST_TEMPLATE.md": "## Release Notes\n- [ ] Update notes\n",
            ".github/PULL_REQUEST_TEMPLATE/ops.md": "## Rollback\n- [ ] Confirm rollback\n",
        }
        self.assert_check(BODY, "Template heading missing: Release Notes\n"
                          "Template checkbox missing: Update notes\n"
                          "Template heading missing: Rollback\n"
                          "Template checkbox missing: Confirm rollback\n", files=files)
        self.assert_check(BODY + "\n**release notes**\n- [x] Update notes\n"
                          "\n### Rollback\n- [ ] Confirm rollback\n", files=files)
