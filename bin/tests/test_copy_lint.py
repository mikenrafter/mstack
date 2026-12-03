"""CLI contract from copy-core/research.md, Proposed core and JSON for Sol."""

import hashlib
import json
import os
import shlex
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / "bin" / "copy-lint"
FIXTURES = Path(__file__).with_name("fixtures") / "copy-lint"
EDGE_BOUNDS = FIXTURES / "edge-bounds.json"
AUDIENCE = "users upgrading to this release"
PROFILE = "public-release-note"


def fixture(name):
    return (FIXTURES / f"{name}.md").read_text(encoding="utf-8")


def span_of(source, fragment):
    """Find the first exact match in the immutable source bytes."""
    needle = fragment.encode("utf-8")
    start = source.encode("utf-8").index(needle)
    return {"start": start, "end": start + len(needle)}


def findings_of(report, kind):
    return [finding for finding in report["findings"] if finding["type"] == kind]


def bounds_for(report, metric):
    return [
        finding for finding in findings_of(report, "bound")
        if finding["bound"]["metric"] == metric
    ]


def observed(report, metric):
    return [round(finding["bound"]["observed"], 9) for finding in bounds_for(report, metric)]


def paragraph(words):
    # "We save each order before printing" contributes exactly six words.
    sentences, remainder = divmod(words, 6)
    full = ["We save each order before printing."] * sentences
    if remainder:
        full.append(" ".join("Print the latest order now".split()[:remainder]) + ".")
    return " ".join(full)


def punctuation_sample(words, hyphens="", semicolons=0):
    # Each compound is one word. Each semicolon follows a separate "Save".
    marked = ["re" + hyphen + "open" for hyphen in hyphens] + ["Save;"] * semicolons
    return " ".join(marked + ["print"] * (words - len(marked))) + ".\n"


def rhythm_sample(first_length, second_length):
    # Alternating lengths keep the mean fixed and put both deviations at equal distance.
    first = " ".join(["Save"] + ["orders"] * (first_length - 1)) + "."
    second = " ".join(["Print"] + ["receipts"] * (second_length - 1)) + "."
    return " ".join([first, second] * 4) + "\n"


class CopyLint(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.directory = Path(temporary.name)
        self.draft = self.directory / "draft.md"
        self.glossary = self.directory / "audience.json"

    def run_cli(self, source, *, terms=None, bounds=None, env=None):
        self.draft.write_bytes(source.encode("utf-8"))
        self.glossary.write_text(json.dumps(terms or {}), encoding="utf-8")
        command = [
            str(SCRIPT), "--profile", PROFILE, "--audience", AUDIENCE,
            "--glossary", str(self.glossary), str(self.draft),
        ]
        if bounds is not None:
            command[1:1] = ["--bounds", str(bounds)]
        self.assertTrue(SCRIPT.is_file(), f"Expected copy-lint at {SCRIPT}")
        return subprocess.run(
            command, cwd=self.directory, env=env, capture_output=True,
            text=True, encoding="utf-8", timeout=15,
        )

    def report(self, source, **options):
        process = self.run_cli(source, **options)
        self.assertEqual(process.returncode, 0, process.stderr)
        try:
            return json.loads(process.stdout)
        except json.JSONDecodeError as error:
            self.fail(f"Expected one JSON report: {error}\n{process.stdout}")

    def test_sentence_bounds_include_five_and_forty_words(self):
        # WHY: CLAIM(copy-lint-sentence-bounds) applies per sentence with inclusive edges.
        # catches: M-101 reports values equal to the bounds as violations.
        source = fixture("sentences")
        short = "We shipped it yesterday."
        long = (
            "When your payment fails, open the app and tap the retry button below "
            "the order total to send the same payment again without typing your "
            "card details or looking up the address you used for the most recent successful online order."
        )
        rows = bounds_for(self.report(source, bounds=EDGE_BOUNDS), "sentence_words")
        self.assertEqual(
            [(row["text"], row["span"], row["bound"]) for row in rows],
            [
                (short, span_of(source, short), {
                    "metric": "sentence_words", "observed": 4, "min": 5, "max": 40,
                }),
                (long, span_of(source, long), {
                    "metric": "sentence_words", "observed": 41, "min": 5, "max": 40,
                }),
            ],
        )

    def test_paragraph_bounds_include_twelve_and_two_hundred_words(self):
        # WHY: CLAIM(copy-lint-paragraph-bounds) evaluates each blank-line-separated block.
        # catches: M-102 reports a paragraph with exactly 12 or 200 words.
        source = "\n\n".join(paragraph(words) for words in (11, 12, 200, 201)) + "\n"
        rows = bounds_for(self.report(source, bounds=EDGE_BOUNDS), "paragraph_words")
        self.assertEqual(
            [(row["text"], row["span"], row["bound"]) for row in rows],
            [
                (paragraph(11), span_of(source, paragraph(11)), {
                    "metric": "paragraph_words", "observed": 11, "min": 12, "max": 200,
                }),
                (paragraph(201), span_of(source, paragraph(201)), {
                    "metric": "paragraph_words", "observed": 201, "min": 12, "max": 200,
                }),
            ],
        )

    def test_punctuation_bounds_count_three_hyphens_and_any_semicolon(self):
        # WHY: CLAIM(copy-lint-rates) counts the specified marks per 100 prose words.
        # catches: M-103 rounds the rate before comparing it, reports an inclusive edge,
        # or counts ASCII hyphens alone.
        # The fixture upper edge is exactly 123 marks in 10,000 words.
        on_upper_edge = "\n".join(
            punctuation_sample(100, "-" * marks) for marks in ([2] * 23 + [1] * 77)
        )
        samples = {
            "absent": punctuation_sample(81),
            "at upper edge": on_upper_edge,
            "short sample": punctuation_sample(49, "-", 1),
            "first eligible": punctuation_sample(50, "-", 1),
            "under": punctuation_sample(82, "-"),
            "over": punctuation_sample(81, "-", 1),
            "unicode hyphen": punctuation_sample(81, "‐"),
            "nonbreaking hyphen": punctuation_sample(81, "‑"),
            "en dash": punctuation_sample(81).replace("print print", "print – print", 1),
            "em dash": punctuation_sample(81).replace("print print", "print — print", 1),
        }
        reports = {label: self.report(source, bounds=EDGE_BOUNDS) for label, source in samples.items()}
        observed_rates = {
            label: {
                row["bound"]["metric"]: (
                    round(row["bound"]["observed"], 9), row["bound"]["min"], row["bound"]["max"]
                )
                for row in findings_of(report, "bound")
                if row["bound"]["metric"] in {"hyphens_per_100_words", "semicolons_per_100_words"}
            }
            for label, report in reports.items()
        }
        # 100 / 81 is above 1.23, while 100 / 82 is below.
        hyphen = (1.234567901, 0, 1.23)
        self.assertEqual(observed_rates, {
            "absent": {},
            "at upper edge": {},
            "short sample": {},
            "first eligible": {"hyphens_per_100_words": (2, 0, 1.23),
                               "semicolons_per_100_words": (2, 0, 0)},
            "under": {},
            "over": {"hyphens_per_100_words": hyphen,
                     "semicolons_per_100_words": (1.234567901, 0, 0)},
            "unicode hyphen": {"hyphens_per_100_words": hyphen},
            "nonbreaking hyphen": {"hyphens_per_100_words": hyphen},
            "en dash": {},
            "em dash": {},
        })
        over = reports["over"]
        hyphen_row = bounds_for(over, "hyphens_per_100_words")[0]
        semicolon_row = bounds_for(over, "semicolons_per_100_words")[0]
        self.assertEqual(hyphen_row["supporting_spans"], [{"start": 2, "end": 3}])
        self.assertEqual(semicolon_row["supporting_spans"], [{"start": 12, "end": 13}])

    def test_supplied_versioned_bounds_allow_both_exact_punctuation_edges(self):
        # WHY: CLAIM(copy-lint-bounds-file) uses the supplied version, including positive minima.
        # catches: M-104 substitutes shipped punctuation limits for the explicit file.
        bounds = FIXTURES / "alternate-bounds.json"
        reports = [
            self.report(punctuation_sample(80, "-" * marks, marks), bounds=bounds)
            for marks in range(4)
        ]
        # For 80 words, zero to three marks give rates of 0, 1.25, 2.5 and 3.75.
        self.assertEqual(
            [(report["bounds_version"], report["bounds_status"],
              observed(report, "hyphens_per_100_words"),
              observed(report, "semicolons_per_100_words")) for report in reports],
            [
                ("test-punctuation-bounds", "provisional", [0], [0]),
                ("test-punctuation-bounds", "provisional", [], []),
                ("test-punctuation-bounds", "provisional", [], []),
                ("test-punctuation-bounds", "provisional", [3.75], [3.75]),
            ],
        )

    def test_burstiness_uses_population_cv_and_inclusive_edges(self):
        # WHY: CLAIM(copy-lint-burstiness) measures sentence lengths over the eligible piece.
        # catches: M-105 uses sample standard deviation or excludes a CV exactly on an edge.
        # Both lengths are equally frequent, so population SD is their distance to the mean (100).
        lengths = [(63, 137), (62, 138), (61, 139), (38, 162), (37, 163), (36, 164)]
        reports = [self.report(rhythm_sample(*pair), bounds=EDGE_BOUNDS) for pair in lengths]
        rows = [
            [(round(row["bound"]["observed"], 9), row["bound"]["min"], row["bound"]["max"])
             for row in bounds_for(report, "sentence_length_cv")]
            for report in reports
        ]
        self.assertEqual(rows, [[(0.37, 0.38, 0.63)], [], [], [], [], [(0.64, 0.38, 0.63)]])
        seven = " ".join(["We put each order on a separate shelf."] * 7)
        short_report = self.report(seven, bounds=EDGE_BOUNDS)
        self.assertEqual(short_report["checks"]["burstiness"]["status"], "insufficient_sample")
        self.assertEqual(observed(short_report, "sentence_length_cv"), [])

    def test_markdown_nonprose_cannot_change_counts_or_sample_eligibility(self):
        # WHY: CLAIM(copy-lint-markdown-prose) counts only the draft's prose, preserving its offsets.
        # catches: M-106 counts fenced/table text, splits after Dr., or drops the trailing fragment.
        source = fixture("markdown")
        fragment = "The table is ready"
        report = self.report(source, bounds=EDGE_BOUNDS)
        self.assertEqual(
            [(row["text"], row["span"], row["bound"]["observed"])
             for row in bounds_for(report, "sentence_words")],
            [(fragment, span_of(source, fragment), 4)],
        )
        # "Dr." is a word, and the inline command stands in for one prose word.
        self.assertEqual(observed(report, "paragraph_words"), [11, 4])
        self.assertEqual(report["checks"]["rates"]["status"], "insufficient_sample")
        self.assertEqual(report["checks"]["burstiness"]["status"], "insufficient_sample")
        self.assertEqual(observed(report, "hyphens_per_100_words"), [])
        self.assertEqual(observed(report, "semicolons_per_100_words"), [])

    def test_missing_explicit_bounds_fails_with_the_path_in_stderr(self):
        # WHY: CLAIM(copy-lint-bounds-required) errors before any edit can use the wrong version.
        # catches: M-107 continues with default bounds after the requested file cannot be read.
        missing = self.directory / "missing-bounds.json"
        process = self.run_cli(fixture("routing"), bounds=missing)
        self.assertNotEqual(process.returncode, 0)
        self.assertIn(str(missing), process.stderr)
        self.assertEqual(process.stdout, "")

    def test_vale_runs_and_routes_its_matches_to_each_skill(self):
        # WHY: CLAIM(copy-lint-vale) uses the installed engine and identifies each originating rule.
        # catches: M-108 replaces Vale with a built-in phrase list or omits one skill's style rules.
        source = fixture("vale")
        vale = shutil.which("vale")
        # Check the product first so red also works on hosts that have yet to install Vale.
        self.assertTrue(SCRIPT.is_file(), f"Expected copy-lint at {SCRIPT}")
        self.assertIsNotNone(vale, "Install Vale to run the copy-lint integration tests")
        invoked = self.directory / "vale-called"
        executable = self.directory / "vale"
        executable.write_text(
            "#!/bin/sh\n"
            f"touch {shlex.quote(str(invoked))}\n"
            f"exec {shlex.quote(vale)} \"$@\"\n",
            encoding="utf-8",
        )
        executable.chmod(0o700)
        env = {**os.environ, "PATH": str(self.directory) + os.pathsep + os.environ["PATH"]}
        rows = findings_of(self.report(source, env=env), "vale")
        self.assertTrue(invoked.is_file(), "copy-lint did not invoke Vale on PATH")
        expected = {
            "in order to": "unslop#23",
            "Before the details": "plain-writing#throat-clearing",
            "To comply with the rule": "writing-copy#rule-5",
        }
        self.assertEqual(
            {row["text"]: (row["rule"], row["span"], row["bound"]) for row in rows},
            {text: (rule, span_of(source, text), None) for text, rule in expected.items()},
        )

    def test_context_depends_on_the_audience_and_records_first_use(self):
        # WHY: CLAIM(copy-lint-context) flags apparatus and unknown acronyms for this audience.
        # catches: M-109 skips empty glossaries or flags known terms and in-draft definitions.
        source = fixture("context")
        empty = findings_of(self.report(source), "context")
        briefed = findings_of(self.report(source, terms={
            "round": "a scheduled pass through all orders",
            "Sol": "the tool that sends the receipt",
            "QZX": "the receipt identifier for this order",
        }), "context")
        flagged = ["rounds", "slices", "holdouts", "ledgers", "agents", "Sol", "QZX"]
        remaining = ["slices", "holdouts", "ledgers", "agents"]
        self.assertCountEqual(
            [(row["text"], row["span"]) for row in empty],
            [(term, span_of(source, term)) for term in flagged],
        )
        self.assertCountEqual(
            [(row["text"], row["span"]) for row in briefed],
            [(term, span_of(source, term)) for term in remaining],
        )

    def test_figurative_spans_are_inventory_for_a_reader(self):
        # WHY: CLAIM(copy-lint-figurative) hands the exact phrase to a reader for interpretation.
        # catches: M-110 inventories only metaphor keywords or forces a rewrite of every match.
        source = fixture("figurative")
        rows = findings_of(self.report(source), "figurative")
        phrases = ["north star", "like a spare tire", "move the needle"]
        self.assertCountEqual(
            [(row["text"], row["span"], row["bound"], row["severity"]) for row in rows],
            [(phrase, span_of(source, phrase), None, "review") for phrase in phrases],
        )
        self.assertEqual([row.get("suggestion") for row in rows], [None, None, None])

    def test_report_identifies_source_and_routes_unicode_byte_spans(self):
        # WHY: CLAIM(copy-lint-report) gives an editor the source, span, evidence and applicable edit.
        # catches: M-111 reports character offsets or gives the two findings the same generic edit.
        source = fixture("routing")
        report = self.report(source, bounds=EDGE_BOUNDS)
        self.assertEqual(
            {key: report[key] for key in (
                "schema_version", "profile", "audience", "offset_unit",
                "source_sha256", "bounds_version", "bounds_status",
            )},
            {
                "schema_version": 1,
                "profile": PROFILE,
                "audience": AUDIENCE,
                "offset_unit": "utf8_byte",
                "source_sha256": hashlib.sha256(source.encode("utf-8")).hexdigest(),
                "bounds_version": "test-edge-bounds",
                "bounds_status": "provisional",
            },
        )
        sentence = {
            "type": "bound",
            "evidence": "sentence_word_count",
            "span": {"start": 38, "end": 60},
            "text": "The holdout proved it.",
            "bound": {"metric": "sentence_words", "observed": 4, "min": 5, "max": 40},
            "severity": "advice",
            "rule": "plain-writing#mechanics",
            "suggestion": "Read this with the previous sentence. Keep it short if it states a distinct fact.",
        }
        context = {
            "type": "context",
            "evidence": "first_use_with_no_audience_glossary_entry",
            "span": {"start": 42, "end": 49},
            "text": "holdout",
            "bound": None,
            "severity": "review",
            "rule": "writing-copy#rules-2-4",
            "suggestion": (
                "State what the test verified if that detail matters to users. "
                "Link the test when readers can use it."
            ),
        }
        self.assertEqual(
            [{key: row[key] for key in sentence} for row in bounds_for(report, "sentence_words")],
            [sentence],
        )
        self.assertEqual(
            [{key: row[key] for key in context} for row in findings_of(report, "context")],
            [context],
        )

    def test_omitting_bounds_uses_the_shipped_untuned_defaults(self):
        # WHY: CLAIM(copy-lint-default-bounds) reports and applies the Q-6 ranges in bounds-defaults.md.
        # catches: M-112 ships the provisional bounds or mislabels the untuned defaults.
        # One four-word sentence in its own paragraph and seven seven-word sentences
        # give 53 words and a sentence length CV of 3 * sqrt(7) / 53, below 0.35.
        # Two hyphens and one semicolon in 53 words exceed both rate maxima.
        source = (
            "We shipped it yesterday.\n\n"
            "Please re-open the app; re-send both orders.\n"
            + "We put each order on separate shelves.\n" * 6
        )
        report = self.report(source)
        self.assertEqual(
            (report["bounds_version"], report["bounds_status"]),
            ("defaults-2026-12-03", "default-untuned"),
        )
        self.assertCountEqual(
            [(row["bound"]["metric"], row["bound"]["min"], row["bound"]["max"])
             for row in findings_of(report, "bound")],
            [
                ("sentence_words", 5, 30),
                ("paragraph_words", 20, 150),
                ("hyphens_per_100_words", 0, 2),
                ("semicolons_per_100_words", 0, 0.5),
                ("sentence_length_cv", 0.35, 0.75),
            ],
        )

    def vale_rows(self, source):
        return [(row["text"], row["span"]) for row in findings_of(self.report(source), "vale")]

    def ordered_spans(self, source, fragments):
        """Each fragment's literal (text, span), searching forward so repeats stay distinct."""
        cursor, expected = 0, []
        for fragment in fragments:
            start = source.index(fragment, cursor)
            expected.append((fragment, {"start": start, "end": start + len(fragment)}))
            cursor = start + len(fragment)
        return expected

    def test_vale_alert_on_a_formatted_phrase_points_to_its_own_source_bytes(self):
        # WHY: CLAIM(copy-lint-vale-spans) Vale matches the rendered phrase, so the source bytes
        # carry the markup. For a whole-line alert, look for the formatted phrase on that line.
        # catches: M-126 searches the source for Vale's rendered text, so markup inside the phrase hides it.
        formatted, plain = "in **order** to", "in order to"
        for source, fragments in (
            (f"Open the app {formatted} retry.\n\nUse the button {plain} save.\n", [formatted, plain]),
            (f"Use the button {plain} save.\n\nOpen the app {formatted} retry.\n", [plain, formatted]),
            (f"Open the app {formatted} retry.\n", [formatted]),
        ):
            with self.subTest(source=source):
                self.assertEqual(self.vale_rows(source), self.ordered_spans(source, fragments))

    def test_vale_alerts_on_one_line_claim_different_occurrences(self):
        # WHY: CLAIM(copy-lint-vale-spans) one line holds a formatted and a plain match. Vale reports the
        # plain one exactly and the formatted one as the whole line; the two must not collapse onto one span.
        # catches: M-114 gives a whole-line alert the first occurrence even when another alert owns it.
        for source, fragments in (
            ("Use in order to save, then in **order** to print and in order to go.\n",
             ["in order to", "in **order** to", "in order to"]),
            ("Use in order to save, then in _order_ to go.\n", ["in order to", "in _order_ to"]),
        ):
            with self.subTest(source=source):
                self.assertEqual(self.vale_rows(source), self.ordered_spans(source, fragments))

    def prose_counts(self, source):
        rates = self.report(source)["checks"]["rates"]
        return rates["prose_words"], rates["hyphens"], rates["semicolons"]

    def test_fenced_code_inside_a_quote_or_list_item_is_not_prose(self):
        # WHY: CLAIM(copy-lint-markdown-prose) a fence is found after the container prefix, so sample code
        # under "10. " or "> " never adds words, hyphens or semicolons.
        # catches: M-115 looks for a fence only at the start of the raw line.
        # catches: M-123 keeps a fence open after its quote or list item ends.
        base = "This release adds a retry button.\n"
        sample = "The sample-only command has a semicolon; the source shows it."
        cases = {
            "control: top-level fence": (base + "\n```text\n" + sample + "\n```\n", (6, 0, 0)),
            "block quote": (base + "\n> ```text\n> " + sample + "\n> ```\n", (6, 0, 0)),
            "two-digit numbered step": (base + "\n10. Run this command:\n\n    ```text\n    " + sample + "\n    ```\n", (9, 0, 0)),
            "bullet": (base + "\n- Run this command:\n\n  ```text\n  " + sample + "\n  ```\n", (9, 0, 0)),
            "quote inside a bullet": (base + "\n- Run it:\n\n  > ~~~\n  > " + sample + "\n  > ~~~\n", (8, 0, 0)),
            "fence ends with its quote": (
                base + "\n> ```text\n> " + sample + "\n\nVisible words stay.\n", (9, 0, 0)),
            "prose after the closed fence": (
                base + "\n> ```text\n> " + sample + "\n> ```\n> Then retry now.\n", (9, 0, 0)),
        }
        for label, (source, expected) in cases.items():
            with self.subTest(label):
                self.assertEqual(self.prose_counts(source), expected)

    def test_an_html_comment_masks_only_its_own_range(self):
        # WHY: CLAIM(copy-lint-markdown-prose) editorial comments are not prose, but the words around them are.
        # catches: M-116 blanks the whole line (or every line) that touches a comment.
        cases = {
            "inline": ("Open the app. <!-- Check screenshot --> Tap retry after the app opens.\n", (9, 0, 0)),
            "across lines": ("Open the app. <!-- Check\nscreenshot --> Tap retry.\n", (5, 0, 0)),
            "two on a line": ("Open <!-- a --> the app <!-- b; c-d --> now.\n", (4, 0, 0)),
            "whole-line comment": ("Open the app.\n<!-- only a note; a-b -->\n\nTap retry now.\n", (6, 0, 0)),
        }
        for label, (source, expected) in cases.items():
            with self.subTest(label):
                self.assertEqual(self.prose_counts(source), expected)

    def sentence_count(self, source):
        return self.report(source)["checks"]["burstiness"]["sentences"]

    def test_punctuation_after_a_bare_url_or_path_still_ends_the_sentence(self):
        # WHY: CLAIM(copy-lint-sentences) a link is not prose, but the period after it is.
        # catches: M-117 lets the URL pattern swallow the terminator after it.
        # catches: M-124 lets the path pattern swallow the terminator after it.
        cases = {
            "url then period": ("Use the link at https://example.org. The app opens.\n", 2),
            "url then question mark": ("Is it at https://example.org? The app opens.\n", 2),
            "path then period": ("Edit docs/readme.md. The app opens.\n", 2),
            "control: url mid-sentence": ("Use https://example.org/a.b to open the app. It works.\n", 2),
        }
        for label, (source, expected) in cases.items():
            with self.subTest(label):
                self.assertEqual(self.sentence_count(source), expected)

    def test_a_period_before_a_lowercase_word_ends_a_sentence_unless_it_is_an_abbreviation(self):
        # WHY: CLAIM(copy-lint-sentences) "iOS" and "iPhone" begin sentences; only an abbreviation or an
        # ellipsis continues one.
        # catches: M-118 treats any period before a lowercase letter as a continuation.
        cases = {
            "iOS": ("Open the app. iOS asks for permission.\n", 2),
            "iPhone": ("Open the app. iPhone users tap retry.\n", 2),
            "plain lowercase noun": ("Open the app. npm installs it.\n", 2),
            "control: Dr.": ("Dr. Lee opens the app. The app asks for permission.\n", 2),
            "control: e.g.": ("Use a tool, e.g. git, to open it. It works.\n", 2),
            "control: ellipsis": ("Wait... and then it opens. It works.\n", 2),
        }
        for label, (source, expected) in cases.items():
            with self.subTest(label):
                self.assertEqual(self.sentence_count(source), expected)

    def undefined_acronyms(self, source):
        return [row["text"] for row in findings_of(self.report(source), "context")]

    def test_an_acronym_is_defined_by_the_words_that_spell_it_beside_it(self):
        # WHY: CLAIM(copy-lint-context) "Terms of Service (TOS)" defines TOS, and "of" counts as the O.
        # catches: M-119 drops connector words from the initials, so a spelled-out O never matches.
        # catches: M-125 requires every connector to carry a letter.
        cases = {
            "connector spelled in the acronym": ("Read the Terms of Service (TOS) before using the site.\n", []),
            "acronym first": ("Read the TOS (Terms of Service) before using the site.\n", []),
            "connector skipped": ("Read the Department of Water (DW) notice today.\n", []),
            "control: no connector": ("Annual recurring revenue (ARR) rose in April.\n", []),
            "control: wrong initials": ("Read the Terms of Use (TOS) before using the site.\n", ["TOS"]),
        }
        for label, (source, expected) in cases.items():
            with self.subTest(label):
                self.assertEqual(self.undefined_acronyms(source), expected)

    def test_an_acronym_cannot_borrow_words_from_an_earlier_sentence_or_paragraph(self):
        # WHY: CLAIM(copy-lint-context) the expansion sits beside the acronym, inside one sentence.
        # catches: M-120 matches initials of any preceding words, even across a sentence boundary.
        cases = {
            "previous sentence": ("Use the network address. (NA) shows the local setting.\n", ["NA"]),
            "previous paragraph": ("Use the network address\n\n(NA) shows the local setting.\n", ["NA"]),
            "previous clause": ("Use the network address, then (NA) shows the local setting.\n", ["NA"]),
            "control: same sentence": ("Use the network address (NA) to show the local setting.\n", []),
        }
        for label, (source, expected) in cases.items():
            with self.subTest(label):
                self.assertEqual(self.undefined_acronyms(source), expected)

    def bounds_with(self, replacement):
        text = (ROOT / "bin" / "copy-lint-data" / "bounds.json").read_text(encoding="utf-8")
        path = self.directory / "tuned-bounds.json"
        path.write_text(text.replace(*replacement), encoding="utf-8")
        return path

    def test_a_bounds_file_with_a_non_finite_number_fails_before_the_draft_is_read(self):
        # WHY: CLAIM(copy-lint-bounds-file) a tuning file is checked as a whole, so an overflowing
        # exponent exits 2 for every draft, naming the file and the metric.
        # catches: M-121 accepts the infinity that "1e309" parses to, then crashes or passes by draft.
        # catches: M-122 reads the draft first.
        cases = {
            "overflowing max": ('"max": 30', '"max": 1e309', "sentence_words"),
            "overflowing min": ('"min": 20', '"min": 1e309', "paragraph_words"),
            "negative infinity": ('"min": 0.35', '"min": -1e309', "sentence_length_cv"),
        }
        drafts = ["Save it after the sync completes.\n", "# Settings\n"]
        for label, (old, new, metric) in cases.items():
            bounds = self.bounds_with((old, new))
            self.assertIn(new, bounds.read_text(encoding="utf-8"), label)
            for source in drafts:
                with self.subTest(label, draft=source):
                    process = self.run_cli(source, bounds=bounds)
                    self.assertEqual(process.returncode, 2, process.stderr)
                    self.assertEqual(process.stdout, "")
                    self.assertIn(str(bounds), process.stderr)
                    self.assertIn(metric, process.stderr)
                    self.assertNotIn("Traceback", process.stderr)
        # An unreadable draft does not hide a bad bounds file: the bounds are checked first.
        bounds = self.bounds_with(('"max": 30', '"max": 1e309'))
        command = [str(SCRIPT), "--profile", PROFILE, "--audience", AUDIENCE,
                   "--bounds", str(bounds), str(self.directory / "missing-draft.md")]
        process = subprocess.run(command, capture_output=True, text=True, encoding="utf-8", timeout=15)
        self.assertEqual(process.returncode, 2)
        self.assertIn(str(bounds), process.stderr)
        self.assertNotIn("missing-draft.md", process.stderr)

    def test_unplaceable_vale_alerts_keep_their_coordinates_and_the_rest_of_the_report(self):
        # WHY: CLAIM(copy-lint-vale-spans) a failed placement must preserve both alerts and bounds.
        # reaches: when the phrase is absent from the reported line, then the alert has no source span.
        # catches: M-113 searches past the reported line into an otherwise unclaimed occurrence.
        # catches: M-133 aborts the report if any alert cannot be placed.
        # catches: M-134 uses a guessed column for an unplaced alert.
        # catches: M-138 trusts columns that run into the next line.
        # catches: M-139 aborts when Vale reports a line past the end of the draft.
        prefix = "Open the app now.\n\nSave "
        source = prefix + "in order to retry.\nPrint in order to finish.\n"
        span = span_of(source, "Print in order to")
        cases = {
            "wrong line": (1, [3, 17]),
            "columns reach the phrase on line 3": (1, [len(prefix) + 1, len(prefix) + len("in order to")]),
            "line past end": (10, [7, 17]),
        }
        for label, (line, columns) in cases.items():
            with self.subTest(label):
                process = self.run_with_vale_alerts(source, (line, columns), (4, [7, 17]))
                self.assertEqual(process.returncode, 0, process.stderr)
                self.assertEqual(process.stderr, "")
                report = json.loads(process.stdout)
                self.assertTrue(findings_of(report, "bound"), report)
                placed, lost = findings_of(report, "vale")
                self.assertEqual(
                    (placed.get("placed"), placed["text"], placed["span"]),
                    (True, "in order to", {"start": span["start"] + len("Print "), "end": span["end"]}),
                )
                self.assertEqual(
                    {key: lost[key] for key in ("placed", "span", "text", "line", "column", "rule", "suggestion")},
                    {"placed": False, "span": None, "text": "in order to", "line": line, "column": columns[0],
                     "rule": "unslop#23", "suggestion": "Filler phrase."},
                )
                self.assertTrue(lost["reason"].strip())

    def run_with_vale_alerts(self, source, *alerts):
        """Run copy-lint with a stub engine that prints exactly these alerts for the draft."""
        stub = self.directory / "vale"
        listing = [{"Check": "Unslop.FillerInOrderTo", "Message": "Filler phrase.", "Severity": "warning",
                    "Match": "in order to", "Line": line, "Span": span} for line, span in alerts]
        (self.directory / "stub.json").write_text(json.dumps({"draft.md": listing}), encoding="utf-8")
        stub.write_text(
            "#!/bin/sh\n"
            f"case \"$1\" in --version) echo 'vale version 3.0.0';; *) cat {shlex.quote(str(self.directory / 'stub.json'))};; esac\n",
            encoding="utf-8")
        stub.chmod(0o700)
        env = {**os.environ, "PATH": str(self.directory) + os.pathsep + os.environ["PATH"]}
        return self.run_cli(source, env=env)

    def test_vale_alert_maps_to_the_prose_occurrence_not_code_or_an_attribute(self):
        # WHY: CLAIM(copy-lint-vale-spans) Vale flags the phrase later on the line. Its columns can
        # point at the earlier copy in inline code or an HTML attribute, or cover the whole line.
        # catches: M-127 searches the reported line without skipping inline code and HTML attributes.
        # catches: M-128 trusts Vale's exact columns even when they point at an unlinted copy.
        formatted, plain = "in **order** to", "in order to"
        cases = {
            "code, then formatted prose": (f"Use `{formatted}` as the example, then act {formatted} to save.\n", formatted),
            "control: code, then plain prose": (f"Use `{plain}` as the example, then act {plain} save.\n", plain),
            "attribute, then plain prose": (f'<a title="{plain}">link</a> then act {plain} save.\n', plain),
            "attribute, then formatted prose": (f'<a title="{plain}">link</a> then act {formatted} save.\n', formatted),
        }
        for label, (source, fragment) in cases.items():
            start = source.rindex(fragment)
            with self.subTest(label):
                self.assertEqual(self.vale_rows(source), [(fragment, {"start": start, "end": start + len(fragment)})])

    def test_a_vale_alert_with_no_linted_occurrence_is_unplaced(self):
        # WHY: CLAIM(copy-lint-vale-spans) an alert remains unplaced if its only source copy is code.
        # reaches: when the only source occurrence is code, then the alert carries Vale's coordinates.
        # catches: M-127 searches the reported line without skipping inline code and HTML attributes.
        # catches: M-128 trusts Vale's exact columns even when they point at an unlinted copy.
        source = "Use `in order to` here.\n"
        for label, span in {"exact columns": [6, 16], "whole line": [1, 23]}.items():
            with self.subTest(label):
                process = self.run_with_vale_alerts(source, (1, span))
                self.assertEqual(process.returncode, 0, process.stderr)
                row, = findings_of(json.loads(process.stdout), "vale")
                self.assertEqual((row["placed"], row["span"]), (False, None))
                self.assertEqual((row["line"], row["column"]), (1, span[0]))

    def test_vale_alerts_survive_inline_syntax_the_mapper_may_not_understand(self):
        # WHY: CLAIM(copy-lint-vale-spans) a live alert survives a source placement failure.
        # reaches: when Vale flags one filler phrase in the rendered line, then one alert reaches the report.
        # catches: M-133 aborts the report when Vale's match crosses a complex link target.
        phrase = "in order to"
        cases = {
            "image alt text": ("![Open Settings in order to enable sync](settings.png)", phrase),
            "link-like syntax inside code": ("Use `[name](` in order to show the prefix in the preview).", phrase),
            "escaped backticks": (r"Type \`in order to\` to continue.", phrase),
            "parentheses in title": (
                'Use in [order](guide.md "Configuration guide (optional)") to save.',
                'in [order](guide.md "Configuration guide (optional)") to',
            ),
            "parentheses in destination": (
                'Use in [order](guide(v2).md "Configuration guide") to save.',
                'in [order](guide(v2).md "Configuration guide") to',
            ),
        }
        for label, (source, fragment) in cases.items():
            with self.subTest(label):
                rows = findings_of(self.report(source + "\n"), "vale")
                self.assertEqual(len(rows), 1, rows)
                self.assertEqual(rows[0]["evidence"], "vale:Unslop.FillerInOrderTo")
                self.assertIn(
                    (rows[0]["placed"], rows[0]["text"], rows[0]["span"]),
                    [(True, fragment, span_of(source, fragment)), (False, phrase, None)],
                )

    def test_vale_places_prose_after_escaped_or_code_delimiters(self):
        # WHY: CLAIM(copy-lint-vale-spans) the filter distinguishes active delimiters from literal ones.
        # reaches: when Markdown delimiters are literal, then the prose occurrence keeps its byte span.
        # catches: M-135 treats a link opener inside inline code as active link syntax.
        # catches: M-136 lets an escaped backtick open inline code.
        phrase = "in order to"
        for source in (
            "Use `[name](` in order to show the prefix in the preview).\n",
            r"Type \`in order to\` to continue." + "\n",
        ):
            with self.subTest(source=source):
                self.assertEqual(self.vale_rows(source), [(phrase, span_of(source, phrase))])

    def test_vale_places_a_phrase_in_image_alt_text(self):
        # WHY: CLAIM(copy-lint-vale-spans) Vale flags image alt text, which is eligible for placement.
        # reaches: when Vale flags an image label, then the alert maps to the label's source bytes.
        # catches: M-137 excludes image labels from the search.
        source = "![Open Settings in order to enable sync](settings.png)\n"
        phrase = "in order to"
        self.assertEqual(self.vale_rows(source), [(phrase, span_of(source, phrase))])

    def test_vale_does_not_place_an_alert_inside_a_complex_link_target(self):
        # WHY: CLAIM(copy-lint-vale-spans) a closing parenthesis inside a title or nested
        # destination need not close the target. Words after it can still belong to the target.
        # reaches: when Vale's match points inside the target, then the report gives it no source span.
        # catches: M-140 treats the unrecognized target tail as eligible source text.
        # catches: M-141 stops the target at the first closing parenthesis.
        phrase = "in order to"
        for target in ('guide.md "(optional) in order to"', 'guide(v(2)).md "in order to"'):
            source = f"Open [the guide]({target}) to continue.\n"
            start = source.index(phrase)
            with self.subTest(target=target):
                process = self.run_with_vale_alerts(source, (1, [start + 1, start + len(phrase)]))
                self.assertEqual(process.returncode, 0, process.stderr)
                row, = findings_of(json.loads(process.stdout), "vale")
                self.assertEqual((row.get("placed"), row["span"]), (False, None))

    def test_vale_fallback_does_not_place_a_phrase_inside_a_longer_word(self):
        # WHY: CLAIM(copy-lint-vale-spans) Vale's word-bounded phrase cannot start in "Spin"
        # or end within "toaster", even if an earlier source substring matches its text.
        # reaches: when the line contains an earlier partial-word copy, then the alert finds the whole phrase.
        # catches: M-142 takes an earlier copy inside a longer word.
        formatted = "in **order** to"
        for prefix in ("Spin order to continue", "Read the in order toaster manual"):
            source = f"{prefix}, then use this {formatted} save.\n"
            with self.subTest(prefix=prefix):
                self.assertEqual(self.vale_rows(source), [(formatted, span_of(source, formatted))])

    def test_vale_columns_cannot_place_a_phrase_inside_a_longer_word(self):
        # WHY: CLAIM(copy-lint-vale-spans) exact columns must point at a whole phrase.
        # reaches: when exact columns land inside a word, then the eligible formatted copy gets the span.
        # catches: M-142 trusts the exact substring even inside a longer word.
        formatted = "in **order** to"
        source = f"Spin order to continue, then use this {formatted} save.\n"
        process = self.run_with_vale_alerts(source, (1, [3, 13]))
        self.assertEqual(process.returncode, 0, process.stderr)
        rows = findings_of(json.loads(process.stdout), "vale")
        self.assertEqual([(row["text"], row["span"]) for row in rows],
                         [(formatted, span_of(source, formatted))])

    def test_vale_alert_spanning_a_titled_link_maps_to_the_literal_span(self):
        # WHY: CLAIM(copy-lint-vale-spans) a link title is part of the link markup, so a phrase that
        # runs through "[order](guide.md "title")" still maps to its own source bytes.
        # catches: M-129 refuses whitespace inside a link target, which a title adds.
        for title in ('"Configuration guide"', "'Configuration guide'"):
            fragment = f"in [order](guide.md {title}) to"
            source = f"Use {fragment} save.\n"
            start = source.index(fragment)
            with self.subTest(title=title):
                self.assertEqual(
                    self.vale_rows(source), [(fragment, {"start": start, "end": start + len(fragment)})])

    def test_a_task_list_checkbox_is_not_prose_and_does_not_move_the_item_width(self):
        # WHY: CLAIM(copy-lint-markdown-prose) "[x]", "[X]" and "[ ]" mark a task, so a checked item counts the
        # same prose as an unchecked one. The checkbox is not part of the item's indentation, so a fence
        # indented under the item still belongs to it.
        # catches: M-130 leaves "[x]" and "[X]" in the prose, where each adds a word.
        # catches: M-131 widens the item by its checkbox, so a fence under the item is no longer bound to it.
        cases = {
            "two items": ("- {} Open the app and retry.\n- {} Check the output.\n", (8, 0, 0)),
            "numbered": ("1. {} Open the app and retry.\n2. {} Check the output.\n", (8, 0, 0)),
            "fence under an item": (
                "- {} Run this command:\n\n  ```text\n  The sample-only command; the source shows it.\n  ```\n", (3, 0, 0)),
            "item with a following line": ("- {} Open the app\n  and retry now.\n", (6, 0, 0)),
            "unclosed fence ends with its item": (
                "- {} Run this:\n\n  ```text\n  The sample; here.\n\nVisible words stay.\n", (5, 0, 0)),
        }
        for label, (template, expected) in cases.items():
            for box in ("[ ]", "[x]", "[X]"):
                with self.subTest(label, box=box):
                    self.assertEqual(self.prose_counts(template.format(box, box)), expected)

    def test_an_acronym_expansion_stays_inside_one_list_item_or_paragraph(self):
        # WHY: CLAIM(copy-lint-context) the expansion sits beside the acronym in one prose block. A list marker
        # starts a new block, so the previous item's words are not an expansion; a wrapped line inside one item is.
        # catches: M-132 checks the gap between the words and "(NA)" but not the block they sit in.
        cases = {
            "separate bullets": ("- Network address\n- (NA) shows the local setting.\n", ["NA"]),
            "separate numbered items": ("1. Network address\n2. (NA) shows the local setting.\n", ["NA"]),
            "paragraph, then an item": ("Network address\n- (NA) shows the local setting.\n", ["NA"]),
            "item, then a nested item": ("- Network address\n  - (NA) shows the local setting.\n", ["NA"]),
            "control: wrapped inside one item": ("- Network address\n  (NA) shows the local setting.\n", []),
            "control: wrapped inside one paragraph": ("Network address\n(NA) shows the local setting.\n", []),
            "control: one line in an item": ("- The network address (NA) shows the local setting.\n", []),
        }
        for label, (source, expected) in cases.items():
            with self.subTest(label):
                self.assertEqual(self.undefined_acronyms(source), expected)
