import importlib.util
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest


SCRIPT = Path(__file__).resolve().parents[2] / "skills/practice-watch/scripts/render-review.py"
SPEC = importlib.util.spec_from_file_location("practice_watch_review", SCRIPT)
review = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(review)


def model():
    return dict(cards=[dict(id="tool", title="A tool", status="Install requested",
                           origin=[], what="Purpose", position="Pending", next="Verify",
                           sources=[], blips=[], text=[], reviewState="TODO",
                           actions=[dict(id="decision", options=["Discuss"],
                                         value="", note="An earlier note")])], sections=[], notes=[])


class ReviewStateTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)

    def state(self, version, values):
        path = self.root / f"review-{version}.state.json"
        path.write_text(json.dumps({version: dict(items={
            key: dict(named=True, value=value, changedAt=stamp)
            for key, (value, stamp) in values.items()
        })}))
        return path

    def test_multi_choice_ticks_come_back_in_the_next_version(self):
        # WHY: owner, 2026-12-18: every decision is a set of checkboxes, and a reopened review must show
        # the ticks already saved instead of asking for them again.
        # catches: a renderer that only restores string values, or names ticks differently from the page
        cards = model()
        cards["cards"][0]["actions"] = [dict(id="decision", multi=True, options=["Run a trial", "Adopt"],
                                             value="", note="")]
        path = self.root / "review-v2.state.json"
        path.write_text(json.dumps({"v2": dict(items={
            "decision--run-a-trial": dict(named=True, checked=True, changedAt=5),
            "decision--adopt": dict(named=True, checked=False, changedAt=5)})}))
        data = review.apply_fields(cards, review.reconcile([path]))
        action = data["cards"][0]["actions"][0]
        self.assertEqual(action["checked"], {"run-a-trial": True, "adopt": False})
        self.assertEqual(data["cards"][0]["ownerChoices"], ["decision: run-a-trial"])

    def test_two_options_that_slug_alike_are_rejected(self):
        # catches: two checkboxes sharing one saved name, so one tick silently sets both
        cards = model()
        cards["cards"][0]["actions"] = [dict(id="decision", multi=True, options=["Run a trial", "run a trial!"],
                                             value="", note="")]
        with self.assertRaises(ValueError):
            review.apply_fields(cards, review.reconcile([]))

    def test_page_carries_sections_and_charts_for_the_template(self):
        # WHY: section colours, icons and charts must reach the page unchanged so they stay stable week to week.
        cards = model()
        cards.update(cardSections=[dict(id="retro", title="Retro", colour="#7b4fb0", icon="retro")],
                     charts=[dict(title="Items", rows=[dict(label="Dec 18", segs=[dict(name="n", value=3, colour="#2c66b0")], text="3")])])
        markup, _ = review.render(cards, version="v1")
        self.assertIn('"cardSections": [{"id": "retro"', markup)
        self.assertIn('"charts": [{"title": "Items"', markup)
        self.assertNotIn("%%REVIEW_JSON%%", markup)

    def test_page_has_copy_state_control_and_page_identity(self):
        markup, _ = review.render(model(), title="Weekly review", version="v2",
                                  path="/research/review-v2.html")
        self.assertIn('<button type="button" id="copy-state">Copy state</button>', markup)
        self.assertIn('navigator.clipboard.writeText(text)', markup)
        self.assertIn("document.execCommand('copy')", markup)
        self.assertIn('id="copy-text" readonly', markup)
        self.assertIn('"path": "/research/review-v2.html"', markup)
        self.assertNotIn("%%PAGE_META%%", markup)

    def test_copied_live_state_and_clipboard_fallbacks_reconcile(self):
        # Exercise the page's actual copy handler with controls changed independently of DATA.
        markup, _ = review.render(model(), title="Weekly review", version="v2",
                                  path="/research/review-v2.html")
        page = self.root / "review-v2.html"
        page.write_text(markup)
        harness = Path(__file__).with_name("practice_watch_copy.cjs")
        for mode in ("clipboard", "legacy", "manual"):
            with self.subTest(mode=mode):
                result = subprocess.run(["node", str(harness), str(page), mode],
                                        capture_output=True, text=True)
                self.assertEqual(result.returncode, 0, result.stderr)
                state = self.root / f"copied-{mode}.state.json"
                state.write_text(result.stdout)
                ledger = self.root / f"copied-{mode}.ledger.json"
                result = subprocess.run(
                    [sys.executable, "-I", str(SCRIPT), "--reconcile-only", "--states",
                     str(state), "--ledger", str(ledger)], capture_output=True, text=True)
                self.assertEqual(result.returncode, 0, result.stderr)
                fields = json.loads(ledger.read_text())["fields"]
                self.assertEqual(fields["decision-discussion"]["value"], "Changed in the live DOM")
                self.assertEqual(fields["tool-reviewed"]["value"], "Done")
                self.assertIs(fields["decision--discuss"]["value"], True)
                self.assertEqual(fields["clarification-answer"]["value"], "Answered")
                self.assertEqual(fields["decision"]["value"], "Discuss")

    def test_section_registry_keeps_the_agreed_shape(self):
        # WHY: owner Q-18 (2026-12-18): four fixed sections plus two theme slots, colours stable week to
        # week; Worth reading splits Reader prose from material to distil into skills.
        registry = json.loads((SCRIPT.parents[1] / "assets" / "sections.json").read_text())
        self.assertEqual([s["id"] for s in registry["fixed"]], ["retro", "improve", "read", "problems"])
        self.assertEqual(len(registry["themeSlots"]), 2)
        read = next(s for s in registry["fixed"] if s["id"] == "read")
        self.assertEqual([g["id"] for g in read["groups"]], ["reader", "distil"])
        self.assertIn("sub-head", (SCRIPT.parents[1] / "assets" / "review.html").read_text())

    def test_late_older_version_comment_beats_newer_snapshot(self):
        old = self.state("v5", {"decision-discussion": ("Later comment", 200),
                                "tool-reviewed": ("Done", 201)})
        new = self.state("v8", {"decision-discussion": ("Stale snapshot", 100)})
        ledger = review.reconcile([new, old])
        result = review.apply_fields(model(), ledger)
        self.assertEqual(result["cards"][0]["actions"][0]["note"], "Later comment")
        self.assertEqual(result["cards"][0]["reviewState"], "Done")
        self.assertEqual(ledger["fields"]["decision-discussion"]["version"], "v5")

    def test_saved_empty_value_clears_note_without_completing_review(self):
        path = self.state("v9", {"decision-discussion": ("", 300),
                                 "decision": ("Discuss", 301)})
        card = review.apply_fields(model(), review.reconcile([path]))["cards"][0]
        self.assertEqual(card["actions"][0]["note"], "")
        self.assertEqual(card["actions"][0]["value"], "Discuss")
        self.assertEqual(card["reviewState"], "TODO")
        self.assertEqual(card["status"], "Install requested")

    def test_ties_are_deterministic_and_visible(self):
        paths = [self.state("v9", {"decision": ("Old", 100)}),
                 self.state("v10", {"decision": ("New", 100)})]
        first, second = review.reconcile(paths), review.reconcile(reversed(paths))
        self.assertEqual(first, second)
        self.assertEqual(first["fields"]["decision"]["value"], "New")
        self.assertEqual(len(first["conflicts"]), 1)

    def test_duplicate_controls_and_invalid_progress_are_rejected(self):
        data = model()
        data["cards"][0]["actions"].append(data["cards"][0]["actions"][0].copy())
        with self.assertRaisesRegex(ValueError, "duplicate control"):
            review.apply_fields(data, review.reconcile([]))
        path = self.state("v2", {"tool-reviewed": ("Discuss", 1)})
        with self.assertRaisesRegex(ValueError, "Invalid review progress"):
            review.apply_fields(model(), review.reconcile([path]))

    def test_page_escapes_script_end_and_preserves_literal_placeholders(self):
        data = model()
        note = "</script><script>bad()</script> <!-- <script> %%INTRO%%"
        data["cards"][0]["actions"][0]["note"] = note
        page, _ = review.render(data, title="<Example>", intro="Actual intro")
        self.assertNotIn("</script><script>bad()", page)
        self.assertIn("&lt;Example&gt;", page)
        self.assertIn("%%INTRO%%", page)
        self.assertNotIn("<!-- <script>", page)
        payload = re.search(r"const DATA=(.*);\nconst el=", page, re.S).group(1)
        self.assertEqual(json.loads(payload)["cards"][0]["actions"][0]["note"], note)

    def test_cli_refuses_to_overwrite_version_or_ignore_missing_states(self):
        source, output = self.root / "cards.json", self.root / "v2.html"
        source.write_text(json.dumps(model()))
        output.write_text("Existing owner review")
        command = [sys.executable, "-I", str(SCRIPT), str(source), str(output), "--version", "v2"]
        result = subprocess.run(command, capture_output=True, text=True)
        self.assertEqual(result.returncode, 2)
        self.assertEqual(output.read_text(), "Existing owner review")
        output.unlink()
        result = subprocess.run(command + ["--states", str(self.root / "missing*.json")],
                                capture_output=True, text=True)
        self.assertEqual(result.returncode, 2)
        self.assertFalse(output.exists())

    def test_cli_exports_latest_decisions_before_cards_exist(self):
        self.state("v3", {"decision-discussion": ("Late note", 900)})
        self.state("v8", {"decision-discussion": ("Old snapshot", 400)})
        ledger = self.root / "decisions.json"
        result = subprocess.run(
            [sys.executable, "-I", str(SCRIPT), "--reconcile-only", "--states",
             str(self.root / "review-*.state.json"), "--ledger", str(ledger)],
            capture_output=True, text=True,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(ledger.read_text())["fields"]["decision-discussion"]["value"],
                         "Late note")


class StarsSectionTests(unittest.TestCase):
    def test_every_star_becomes_a_card_with_ignore_preselected(self):
        base = dict(cards=[], cardSections=[], stars=[
            dict(id="star-a", full_name="o/a", url="https://github.com/o/a", starred_at="2026-12-20T00:00:00Z",
                 what="A tool", suggested="ignore", reason="Not needed"),
            dict(id="star-b", full_name="o/b", url="https://github.com/o/b", starred_at="2026-12-21T00:00:00Z",
                 what="B tool", suggested="install", reason="Fills a gap")])
        result = review.stars_to_cards(base)
        self.assertEqual([c["id"] for c in result["cards"]], ["star-b", "star-a"])
        self.assertEqual([s["id"] for s in result["cardSections"]], ["stars"])
        action = result["cards"][0]["actions"][0]
        self.assertEqual(action["value"], "Ignore")
        self.assertTrue(action["buttons"])
        self.assertEqual(action["options"], ["Ignore", "Dig deeper", "Install", "What was this again?"])
        self.assertIn("Install: Fills a gap", result["cards"][0]["fields"][-1][1])
        ledger = dict(fields={"star-b-call": dict(value="Dig deeper")})
        self.assertEqual(review.apply_fields(result, ledger)["cards"][0]["actions"][0]["value"], "Dig deeper")

    def test_review_without_stars_is_unchanged(self):
        base = dict(cards=[], cardSections=[])
        self.assertIs(review.stars_to_cards(base), base)
