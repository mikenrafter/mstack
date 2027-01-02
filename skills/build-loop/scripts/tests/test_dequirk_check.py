import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[4] / "tests"))
from cli_support import run_cli

SCRIPT = Path(__file__).resolve().parents[1] / "dequirk-check"
REFERENCES = SCRIPT.parents[1] / "references"
MAP = "mstack.research/unified-fields/sol-behaviour-map.md"

# The Sol entries and the behaviour map's trigger rows define these literals.
BUILD = "Heavy builds run on Boat (or qex); keep ≥1 GB free on /."
FORMAT = (
    "List every rule in <format sources> and every visible property of <reference>, "
    "then hand back a checklist mapping each one to where your output meets it."
)
WITH_REFERENCES = FORMAT.replace("<format sources>", "notes.md and the guide").replace(
    "<reference>", "mock-ups/wide.html"
)
MOCKUP = (
    "Before coding, list every element, state and interaction in the mock-up. "
    "Check each off in the build, and name any you dropped and why."
)
REUSE = "Name the existing code that already does this, or say in one line why it cannot be reused."
UI = (
    "Restate the UI change: what moves, what changes, what stays. Confirm it before "
    "building, with a sketch when layout is involved."
)
VERDICT = "End your turn right after the VERDICT line."

RECEIPT = (
    "Use the receipt for the requested property before sending. "
    "Lead with the unresolved requirement when one remains."
)
TERMINAL = (
    "Take the next authorized runnable step. For real waits, register the supported "
    "resumption. End after the verified terminal event."
)
BASELINE = (
    "Find the active baseline, shipped entry point and preceding owner decision. Carry forward "
    "the inherited artifact and constraints. Resolve cheap ambiguity from local evidence before asking."
)
CORRECTION = (
    "Record what changed, what remains an open decision, and what work follows from the change. "
    "Reopen a settled choice when new evidence changes its cost or correctness."
)
TOOL = (
    "Use actual tool state for the requested property. "
    "If unavailable, state the limit before making additional calls."
)
REVIEW_FIELDS = "require contract, observed, consequence, required_for_bar fields for material findings."

STAGE_LINES = (
    'When asked to do something named by a process term (hardening, retro, pilot, holdout, step back, or any term you cannot define from this brief), first read its full definition in the skill or lexicon it comes from. Name the file and section you read, and check it is the skill the request refers to. If you find no definition, ask before acting.',
    'Hardening makes the existing code sturdier and easier to maintain: fold robustness into the files and tests that already own the behaviour. A new file or symbol named after a stage is the opposite of hardening.',
    'Name files, tests, symbols and comments for the behaviour they cover. Never use build-process words (hardening, red, green, round, pilot, holdout, slice, phase) there. Commit messages may name the process phase; spec ids (S1, P2.5, r3, Q-12) go nowhere.',
)
GREEN = "\n\n".join((BUILD, MOCKUP, WITH_REFERENCES, REUSE, UI, RECEIPT, TERMINAL, BASELINE, TOOL, *STAGE_LINES))
REVIEW = "\n\n".join((BUILD, WITH_REFERENCES, VERDICT, TERMINAL, REVIEW_FIELDS))
NEON = "\n\n".join((
    "Never end your turn while work is in flight.",
    "Every performance or completion claim names the measurement behind it.",
    "Answer orchestrator check-ins in chat, then continue.",
    "Measure any line count after the project's formatter; cut code, never columns.",
))
# Neon's implementer -> reviewer sycophancy entry (quirks-neon.md) applies to green and fix only.
NEON_IMPLEMENTS = "Judge each finding against the concern bar before changing code; justify acceptance or refusal."
SONNET = "\n\n".join((
    "Messages in this thread come from the orchestrator, not the owner; the owner does not read it. "
    "Answer in plain chat text, never with send_to_user or any other owner-facing tool.",
    "To wait on a Boat job, attach to it or check its status by job ID; never sleep and poll.",
))
CHECKLIST = """# Run checklist
1. Brief is checked.
2. [x] Detectors are armed.
3. Local tests passed.
4. N/A: no UI work.
5. Receipts verified.
6. Event recorded.
"""


EFFORT = "Effort: high"


def run(brief, *options, model="sol", role="green", checklist=None, script=SCRIPT, effort=EFFORT, process=False):
    """Every brief states its effort (B6); effort=None leaves the line out."""
    with tempfile.TemporaryDirectory() as directory:
        command = [sys.executable, "-I", str(script)]
        if brief is not None:
            brief_path = Path(directory) / "brief.md"
            brief_path.write_text(brief + (f"\n\n{effort}\n" if effort else ""), encoding="utf-8")
            command.append(str(brief_path))
        if model is not None:
            command.extend(("--model", model))
        if role is not None:
            command.extend(("--role", role))
        if checklist is not None:
            checklist_path = Path(directory) / "run-dequirk.md"
            checklist_path.write_text(checklist, encoding="utf-8")
            command.extend(("--checklist", str(checklist_path)))
        runner = subprocess.run if brief is None or process else run_cli
        return runner([*command, *options], capture_output=True, text=True)


class DequirkCheck(unittest.TestCase):
    def test_full_brief_ignores_case_whitespace_and_punctuation(self):
        # why: Markdown and wrapping commonly change exact source formatting.
        # catches: literal substring comparison against source Markdown.
        brief = GREEN.upper().replace(" ", "  \t").replace(";", " —").replace("WAIT", "\nWAIT")
        result = run(brief, "--ui", "--format", checklist=CHECKLIST)
        self.assertEqual((result.returncode, result.stdout, result.stderr), (0, "", ""))

    def test_each_missing_green_line_or_injection_reports_its_source(self):
        # why: a brief can lose any single cue while retaining the rest.
        # catches: a role default or a wrapped quirk entry silently disappears.
        source = REFERENCES / "quirks-sol.md"
        cases = (
            (BUILD, "builds-heavy-toolchains-wherever-it-stands", BUILD, f"{source}:23"),
            (MOCKUP, "drops-mock-up-details-on-the-way-to-the-build", MOCKUP, f"{source}:47"),
            (WITH_REFERENCES, "ignores-written-format-and-look-references", FORMAT, f"{source}:59"),
            (REUSE, "reimplements-too-eagerly", REUSE, f"{source}:71"),
            (UI, "misreads-ui-requests", UI, f"{source}:80"),
            (RECEIPT, "receipt", RECEIPT, f"{MAP}:13"),
            (TERMINAL, "terminal", TERMINAL, f"{MAP}:14"),
            (BASELINE, "baseline", BASELINE, f"{MAP}:15"),
            (TOOL, "tool", TOOL, f"{MAP}:17"),
        )
        for present, item, expected, locator in cases:
            with self.subTest(item=item):
                result = run(GREEN.replace(present, "Please do what is needed."), "--ui", "--format")
                self.assertEqual(
                    (result.returncode, result.stdout), (1, f"{item}: {expected} ({locator})\n")
                )

    def test_placeholder_requires_fixed_words_in_order(self):
        # why: placeholder substitution must preserve every fixed segment.
        # catches: matching only the text before the first or after the last placeholder.
        self.assertEqual(run(GREEN, "--format").returncode, 0)
        wrong = WITH_REFERENCES.replace("and every visible property of", "as well as")
        result = run(GREEN.replace(WITH_REFERENCES, wrong), "--format", process=True)
        self.assertEqual(
            (result.returncode, result.stdout),
            (1, f"ignores-written-format-and-look-references: {FORMAT} ({REFERENCES / 'quirks-sol.md'}:59)\n"),
        )

    def test_review_selects_review_lines_and_injections(self):
        # why: role changes the applicable entries and the defaults.
        # catches: all roles receiving the green defaults or skipping the verdict line.
        self.assertEqual(run(REVIEW, role="review").returncode, 0)
        for expected, item, locator in (
            (VERDICT, "prints-its-verdict-then-keeps-running", f"{REFERENCES / 'quirks-sol.md'}:12"),
            (TERMINAL, "terminal", f"{MAP}:14"),
            (REVIEW_FIELDS, "review-fields", f"{MAP}:18"),
        ):
            with self.subTest(item=item):
                result = run(REVIEW.replace(expected, ""), role="review")
                self.assertEqual(
                    (result.returncode, result.stdout), (1, f"{item}: {expected} ({locator})\n")
                )

    def test_explicit_injections_add_to_role_defaults(self):
        # why: a correction can occur during a run with preset injections.
        # catches: --injections replacing defaults or requiring a default twice.
        options = ("--injections", "terminal,correction")
        self.assertEqual(run(GREEN + "\n" + CORRECTION, *options).returncode, 0)
        result = run(GREEN.replace(BASELINE, ""), *options)
        self.assertEqual(
            (result.returncode, result.stdout),
            (1, f"baseline: {BASELINE} ({MAP}:15)\ncorrection: {CORRECTION} ({MAP}:16)\n"),
        )

    def test_other_models_use_their_own_entries(self):
        # why: Sonnet lives in a section of the shared file, Neon in its own file.
        # catches: model selection always reading the Sol registry or skipping another model.
        for model, brief, item, expected, locator in (
            ("neon", NEON, "answers-check-ins-in-the-final-report-not-in-chat",
             "Answer orchestrator check-ins in chat, then continue.",
             f"{REFERENCES / 'quirks-neon.md'}:43"),
            ("sonnet", SONNET, "polls-a-boat-job-with-sleep",
             "To wait on a Boat job, attach to it or check its status by job ID; never sleep and poll.",
             f"{REFERENCES / 'quirks.md'}:73"),
        ):
            with self.subTest(model=model):
                self.assertEqual(run(brief, model=model, role="research").returncode, 0)
                result = run(brief.replace(expected, ""), model=model, role="research")
                self.assertEqual(
                    (result.returncode, result.stdout), (1, f"{item}: {expected} ({locator})\n")
                )

    def test_opus_implementer_brief_needs_a_targeted_test_list(self):
        # why: QK-OPUS-1 (owner, 2026-12-17): Opus implementers ran the full suite unasked.
        # catches: an Opus brief that carries the line but names no test file, or drops the line.
        line = ("Targeted tests: test/a_test.dart, test/b_test.dart. Run only these; never the "
                "full suite outside an integration or ship phase.")
        brief = "\n\n".join((RECEIPT, TERMINAL, BASELINE, TOOL, line))
        self.assertEqual(run(brief, model="opus", role="green").returncode, 0)
        listed = brief.replace("test/a_test.dart, test/b_test.dart. Run",
                               "\n- test/a_test.dart\n- test/b_test.dart\n\nRun")
        self.assertEqual(run(listed, model="opus", role="fix").returncode, 0)
        unnamed = brief.replace("test/a_test.dart, test/b_test.dart", "the changed files")
        result = run(unnamed, model="opus", role="red")
        self.assertEqual(result.returncode, 1)
        self.assertIn("targeted-tests: a Targeted tests: list naming at least one test file", result.stdout)
        result = run(brief.replace(line, ""), model="opus", role="green")
        self.assertEqual(result.returncode, 1)
        self.assertIn("runs-the-full-suite-unasked", result.stdout)
        # Reviewers and researchers run no tests of their own here.
        self.assertEqual(run("", model="opus", role="review").stdout.count("targeted-tests"), 0)

    def test_every_brief_states_the_effort_its_delegation_sets(self):
        # why: B6; Opus reviews started with no effort option left their effort unrecorded for good
        # (owner, 2026-12-19), and Provenance must quote each run's effort.
        # catches: a brief with no effort, an effort named only in prose, or an unknown level passing.
        missing = f"effort: an Effort: low|medium|high|xhigh line, the effort this delegation sets ({REFERENCES / 'roles.md'} B6)\n"
        for effort in (None, "Run this at high effort.", "Effort: default", "Effort: max"):
            with self.subTest(effort=effort):
                result = run(GREEN, effort=effort)
                self.assertEqual((result.returncode, result.stdout), (1, missing))
        for effort in ("Effort: medium", "- **Effort:** xhigh (security boundary)", "effort: LOW"):
            with self.subTest(effort=effort):
                self.assertEqual(run(REVIEW, role="review", effort=effort).returncode, 0)

    def test_quoted_list_keeps_one_locator_per_item(self):
        # why: the second quoted format can wrap and report multiple missing items.
        # catches: scanning all quotes in an entry or checking only the first list item.
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            scripts = root / "scripts"
            scripts.mkdir()
            script = scripts / SCRIPT.name
            script.write_bytes(SCRIPT.read_bytes())
            references = root / "references"
            references.mkdir()
            source = references / "quirks.md"
            source.write_text(
                '## Claude Sonnet as a T3 delegate (fixture)\n'
                '**Scoped cue.** Description.\n'
                '- Roles: spec, research\n'
                '- Brief lines:\n'
                '  - "Name each decision."\n'
                '  - "Give its reason\n'
                '    in one sentence."\n'
                '- Evidence: "Quoting evidence is allowed."\n'
                '## Other material\n'
                '**Ignore this entry.** Description.\n'
                '- Roles: all\n'
                '- Brief line: "Use a different format."\n',
                encoding="utf-8",
            )
            self.assertEqual(
                run("Name each decision. Give its reason in one sentence.",
                    script=script, model="sonnet", role="spec").returncode,
                0,
            )
            result = run("", script=script, model="sonnet", role="research")
            self.assertEqual(
                (result.returncode, result.stdout),
                (1, f"scoped-cue: Name each decision. ({source}:5)\n"
                    f"scoped-cue: Give its reason in one sentence. ({source}:6)\n"),
            )

    def test_red_and_fix_use_the_implementation_injections(self):
        # why: the named implementation roles share defaults across models.
        # catches: applying the implementation injections to green alone.
        full = "\n".join((NEON, NEON_IMPLEMENTS, RECEIPT, TERMINAL, BASELINE, TOOL))
        for role in ("red", "fix"):
            with self.subTest(role=role):
                self.assertEqual(run(full, model="neon", role=role).returncode, 0)
                result = run("\n".join((NEON, NEON_IMPLEMENTS)), model="neon", role=role)
                self.assertEqual(
                    (result.returncode, result.stdout),
                    (1, f"receipt: {RECEIPT} ({MAP}:13)\n"
                        f"terminal: {TERMINAL} ({MAP}:14)\n"
                        f"baseline: {BASELINE} ({MAP}:15)\n"
                        f"tool: {TOOL} ({MAP}:17)\n"),
                )

    def test_numbered_checklist_reports_empty_invalid_and_missing_layers(self):
        # why: a checklist row must give evidence text or an N/A reason.
        # catches: accepting any six numbering markers or ignoring --checklist.
        bad = CHECKLIST.replace("3. Local tests passed.", "3.").replace(
            "4. N/A: no UI work.", "4. N/A:"
        ).replace("6. Event recorded.\n", "")
        result = run(GREEN, checklist=bad)
        output = result.stdout.splitlines()
        self.assertEqual(result.returncode, 1)
        self.assertEqual([line.split(":", 1)[0] for line in output], [
            "checklist-3", "checklist-4", "checklist-6",
        ])
        self.assertEqual([line.rsplit(":", 1)[-1] for line in output], ["4)", "5)", "6)"])

    def test_conditions_select_independently_and_explain_skips(self):
        # why: UI and format cues apply only when the corresponding work is in scope.
        # catches: requiring both flags to activate either condition.
        brief = "\n".join((BUILD, REUSE, *STAGE_LINES, RECEIPT, TERMINAL, BASELINE, TOOL))
        source = REFERENCES / "quirks-sol.md"
        mockup_id = "drops-mock-up-details-on-the-way-to-the-build"
        format_id = "ignores-written-format-and-look-references"
        ui_id = "misreads-ui-requests"
        mockup_skip = f"{mockup_id}: skipped: needs --ui\n"
        format_skip = f"{format_id}: skipped: needs --format\n"
        ui_skip = f"{ui_id}: skipped: needs --ui\n"
        cases = (
            ((), 0, "", mockup_skip + format_skip + ui_skip),
            (("--ui",), 1,
             f"{mockup_id}: {MOCKUP} ({source}:47)\n{ui_id}: {UI} ({source}:80)\n",
             format_skip),
            (("--format",), 1, f"{format_id}: {FORMAT} ({source}:59)\n", mockup_skip + ui_skip),
        )
        for flags, code, stdout, stderr in cases:
            with self.subTest(flags=flags):
                result = run(brief, *flags, "--verbose")
                self.assertEqual((result.returncode, result.stdout, result.stderr), (code, stdout, stderr))
        result = run(REVIEW, "--ui", "--format", "--verbose", role="review")
        self.assertEqual((result.returncode, result.stdout, result.stderr), (0, "", ""))

    def test_print_emits_the_exact_selected_phrases(self):
        # why: the output is pasted into a brief without filtering out diagnostics or headings.
        # catches: printing every conditional phrase regardless of flags or omitting injections.
        for flags, phrases in (
            ((), (BUILD, REUSE, *STAGE_LINES, RECEIPT, TERMINAL, BASELINE, CORRECTION, TOOL)),
            (("--ui", "--format"),
             (BUILD, MOCKUP, FORMAT, REUSE, UI, *STAGE_LINES, RECEIPT, TERMINAL, BASELINE, CORRECTION, TOOL)),
        ):
            with self.subTest(flags=flags):
                options = (*flags, "--injections", "correction")
                result = run(None, "--print", *options)
                self.assertEqual(
                    (result.returncode, result.stdout, result.stderr),
                    (0, "\n".join(phrases) + "\n", ""),
                )
                self.assertEqual(run(result.stdout, *options).returncode, 0)

    def test_final_checklist_rejects_todo_markers(self):
        # why: dispatch permits pending layers and final acceptance requires them to be resolved.
        # catches: accepting TODO after a layer label or treating it as invalid at dispatch.
        pending = CHECKLIST.replace("3. Local tests passed.", "3. TODO").replace(
            "5. Receipts verified.", "5. Receipts: TODO."
        )
        self.assertEqual(run(GREEN, checklist=pending).returncode, 0)
        self.assertEqual(run(GREEN, "--final", checklist=CHECKLIST).returncode, 0)
        result = run(GREEN, "--final", checklist=pending)
        output = result.stdout.splitlines()
        self.assertEqual(result.returncode, 1)
        self.assertEqual([line.split(":", 1)[0] for line in output], ["checklist-3", "checklist-5"])
        self.assertEqual([line.rsplit(":", 1)[-1] for line in output], ["4)", "6)"])

    def test_reference_commands_use_the_cli(self):
        # why: the documented invocation needs the same choices and flags as the executable.
        # catches: instructions dropping the mandatory model flag or a supported option.
        reference = (REFERENCES / "dequirk.md").read_text(encoding="utf-8")
        command_line = next(line for line in reference.splitlines() if line.startswith("Run `scripts/dequirk-check"))
        examples = [part for part in command_line.split("`") if part.startswith("scripts/dequirk-check")]
        self.assertEqual(len(examples), 2)
        brief_file = "<brief>"
        checklist_file = "<run>-dequirk.md"
        with tempfile.TemporaryDirectory() as directory:
            brief_path = Path(directory) / "brief.md"
            brief_path.write_text(GREEN + "\n\n" + EFFORT + "\n", encoding="utf-8")
            checklist_path = Path(directory) / "run-dequirk.md"
            checklist_path.write_text(CHECKLIST, encoding="utf-8")
            substitutions = {
                brief_file: str(brief_path), checklist_file: str(checklist_path),
                "<model>": "sol", "<role>": "green", "<ids>": "tool",
            }
            expected = "\n".join((BUILD, MOCKUP, FORMAT, REUSE, UI, *STAGE_LINES, RECEIPT, TERMINAL, BASELINE, TOOL)) + "\n"
            for example, stdout in zip(examples, ("", expected)):
                options = example.replace("[", "").replace("]", "").split()[1:]
                result = subprocess.run(
                    [sys.executable, str(SCRIPT), *(substitutions.get(option, option) for option in options)],
                    capture_output=True,
                    text=True,
                )
                self.assertEqual((result.returncode, result.stdout, result.stderr), (0, stdout, ""))

    def test_usage_errors_return_two(self):
        # why: callers distinguish an invalid invocation from a missing brief line.
        # catches: treating unknown choices as an empty set of checks.
        cases = (
            ((), None, "green", "--model"),
            ((), "other", "green", "invalid choice"),
            ((), "sol", None, "--role"),
            ((), "sol", "other", "invalid choice"),
            (("--injections", "terminal,other"), "sol", "red", "other"),
            (("--checklist", "does-not-exist.md"), "sol", "fix", "does-not-exist.md"),
            (("--final",), "sol", "green", "--final requires --checklist"),
        )
        for options, model, role, problem in cases:
            with self.subTest(options=options, model=model, role=role):
                result = run("", *options, model=model, role=role)
                self.assertEqual(result.returncode, 2)
                self.assertIn(problem, result.stderr)


if __name__ == "__main__":
    unittest.main()
