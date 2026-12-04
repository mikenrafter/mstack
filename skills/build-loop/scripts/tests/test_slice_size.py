import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


SCRIPT = Path(__file__).resolve().parents[1] / "slice-size"


class SliceSize(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)

    def cli(self, *args):
        return subprocess.run([sys.executable, "-I", str(SCRIPT), *map(str, args)],
                              cwd=self.root, capture_output=True, text=True)

    def test_check_accepts_both_inclusive_edges(self):
        # why: a slice on either endpoint of the trial band needs no flag.
        # catches: M-701
        for normal, hidden, methods, module in [(3, 2, 2, []), (8, 4, 5, ["--module", "ui"])]:
            with self.subTest(normal=normal):
                result = self.cli("check", "--normal", normal, "--hidden", hidden,
                                  "--methods", methods, *module)
                self.assertEqual((result.returncode, result.stdout, result.stderr), (0, "", ""))

    def test_check_reports_every_out_of_band_field(self):
        # why: the planner needs all violations even if the first field fails.
        # catches: returning after the first violation
        result = self.cli("check", "--normal", 9, "--hidden", 1, "--methods", 6,
                          "--module", "ui", "--module", "engine")
        self.assertEqual((result.returncode, result.stdout), (
            1, "normal tests: 9 (expected 3–8)\nhidden tests: 1 (expected 2–4)\n"
            "methods: 6 across 2 modules (expected 2–5; up to 10 in one module)\n"))

    def test_check_lets_small_slices_span_modules_and_caps_one_module_slices(self):
        # why: up to 5 methods may span modules; more only inside one module, up to its own cap
        # (owner, 2026-12-04, Q-08).
        # catches: treating "one module" as a limit on every slice, or leaving one-module slices uncapped
        for methods, modules, code in [(4, ["a", "b", "c"], 0), (7, ["a"], 0), (10, [], 0),
                                       (7, ["a", "b"], 1), (11, ["a"], 1)]:
            with self.subTest(methods=methods, modules=modules):
                flags = [x for m in modules for x in ("--module", m)]
                result = self.cli("check", "--normal", 3, "--hidden", 2, "--methods", methods, *flags)
                self.assertEqual(result.returncode, code, result.stdout)

    def test_check_green_only_slice_rejects_new_tests_and_skips_the_test_band(self):
        # why: a green-only slice (owner, 2026-12-04 pilot) may edit existing tests but adds none.
        # catches: holding a green-only slice to the 3–8 / 2–4 test band, or letting it add tests
        ok = self.cli("check", "--green-only", "--normal", 0, "--hidden", 0, "--methods", 2)
        self.assertEqual((ok.returncode, ok.stdout, ok.stderr), (0, "", ""))
        bad = self.cli("check", "--green-only", "--normal", 1, "--hidden", 2, "--methods", 2)
        self.assertEqual((bad.returncode, bad.stdout), (
            1, "green-only slice adds 1 normal and 2 hidden tests (expected none)\n"))

    def test_check_allows_one_green_only_slice_per_feature(self):
        # why: the pilot caps green-only slices at one per feature, so the planner must see an earlier one.
        # catches: a second green-only slice passing the gate, or the same slice re-checked failing
        base = ["--feature", "auth", "--kind", "other", "--red-model", "sol", "--green-model", "sonnet",
                "--reviewer-model", "opus"]
        rec = self.cli("record", *base, "--slice", 3, "--green-only", "--normal", 0, "--hidden", 0, "--methods", 2)
        self.assertEqual(rec.returncode, 0, rec.stderr)
        log = json.loads((self.root / "slices" / "auth" / "03.jsonl").read_text())
        self.assertIs(log["green_only"], True)
        same = self.cli("check", "--green-only", "--feature", "auth", "--slice", 3,
                        "--normal", 0, "--hidden", 0, "--methods", 2)
        self.assertEqual((same.returncode, same.stdout), (0, ""))
        second = self.cli("check", "--green-only", "--feature", "auth", "--slice", 4,
                          "--normal", 0, "--hidden", 0, "--methods", 2)
        self.assertEqual((second.returncode, second.stdout), (
            1, "green-only slice: auth already has one (slice 3); the pilot allows one per feature\n"))

    def test_record_appends_to_testquest_log_without_rewriting_existing_event(self):
        # why: preserve the original gate bytes, including a valid final row without a newline.
        # catches: truncating the log or appending without a separator
        log = self.root / "slices" / "search" / "03.jsonl"
        log.parent.mkdir(parents=True)
        gate = b'{"after_green":true,"commit":"abc","event":"gate-ok","feature":"search","slice":3}'
        log.write_bytes(gate)
        result = self.cli("record", "--feature", "search", "--slice", 3, "--normal", 9, "--hidden", 2,
                          "--methods", 4, "--module", "query.py", "--kind", "parsing",
                          "--red-model", "sol-1", "--green-model", "opus-2", "--reviewer-model", "neon-3",
                          "--ledger", self.root / "search-03.ledger.json")
        self.assertEqual(result.returncode, 0, result.stderr)
        original, appended = log.read_bytes().splitlines()
        self.assertEqual(original, gate)
        self.assertEqual(json.loads(appended), {
            "event": "slice-size", "feature": "search", "slice": 3, "normal": 9, "hidden": 2,
            "methods": 4, "modules": ["query.py"], "kind": "parsing", "red_model": "sol-1",
            "green_model": "opus-2", "reviewer_model": "neon-3",
            "ledger": "../../search-03.ledger.json",
        })

    def write_slice(self, root, feature, number, kind, models, sizes, rounds, *, earlier=None):
        log = root / "slices" / feature / f"{number:02d}.jsonl"
        log.parent.mkdir(parents=True, exist_ok=True)
        normal, hidden, methods, modules = sizes
        red, green, reviewer = models
        event = dict(event="slice-size", feature=feature, slice=number, kind=kind, normal=normal,
                     hidden=hidden, methods=methods, modules=modules, red_model=red,
                     green_model=green, reviewer_model=reviewer)
        gate = dict(event="gate-ok", feature=feature, slice=number, after_green=True, commit="sha-0")
        events = [gate, event] if earlier is None else [event | {"normal": earlier}, gate, event]
        log.write_text("".join(json.dumps(row) + "\n" for row in events))
        if rounds is not None:
            ledger = dict(schema=2, rounds=[
                dict(n=index, tier=1, sha=f"sha-{index}", reviewer="neon", model=reviewer)
                for index in range(1, rounds + 1)
            ])
            log.with_suffix(".ledger.json").write_text(json.dumps(ledger))

    def test_tune_joins_rounds_and_pools_kinds_inside_each_model_version(self):
        # why: collisions across projects, repeated records, and slower or pending slices
        # must not distort the reviewed sample or proposal.
        # catches: pooling versions, grouping by kind, or ignoring the ledger
        first = self.root / "first"
        second = self.root / "second"
        models = ("sol-1", "sol-1", "neon-3")
        self.write_slice(first, "search", 1, "state", models, (3, 4, 5, []), 1, earlier=20)
        self.write_slice(second, "search", 1, "io", models, (6, 2, 2, ["m"]), 1)
        self.write_slice(first, "search", 2, "parsing", ("sol-1", "sol-2", "neon-3"),
                         (11, 7, 8, ["m", "n"]), 3)
        self.write_slice(second, "search", 2, "ui", models, (30, 20, 15, []), None)
        before = {path: path.read_bytes() for path in self.root.rglob("*") if path.is_file()}

        result = self.cli("tune", self.root, second)
        # Median round counts are 1 for neon-3 and sol-1, and 3 for sol-2.
        self.assertEqual(result.stdout, (
            "neon-3 (n=3, proposed from 2): normal 3–6, hidden 2–4, methods across modules none, in one module 2–5\n"
            "sol-1 (n=3, proposed from 2): normal 3–6, hidden 2–4, methods across modules none, in one module 2–5\n"
            "sol-2 (n=1, proposed from 1): normal 11–11, hidden 7–7, methods across modules 8–8, in one module none\n"
        ))
        self.assertEqual((result.returncode, result.stderr), (0, "1 slice without review rounds\n"))
        self.assertEqual({path: path.read_bytes() for path in self.root.rglob("*") if path.is_file()}, before)

    def test_tune_counts_a_shared_review_ledger_for_each_slice_it_covers(self):
        # why: one review round covers three slices, so slices in a batch share one ledger.
        # catches: rejecting a ledger shared by the slices of one review batch
        models = ("sol-1", "sol-1", "opus-5")
        for number in (1, 2, 3):
            self.write_slice(self.root, "batch", number, "state", models, (4, 3, 3, ["m"]), None)
        ledger = dict(schema=2, rounds=[dict(n=1, tier=1, sha="s1", reviewer="opus", model="opus-5"),
                                        dict(n=2, tier=1, sha="s2", reviewer="opus", model="opus-5")])
        (self.root / "batch-1-3.ledger.json").write_text(json.dumps(ledger))
        for number in (1, 2, 3):
            log = self.root / "slices" / "batch" / f"{number:02d}.jsonl"
            rows = [json.loads(line) for line in log.read_text().splitlines()]
            rows[-1]["ledger"] = "../../batch-1-3.ledger.json"
            log.write_text("".join(json.dumps(row) + "\n" for row in rows))
        result = self.cli("tune", self.root)
        self.assertEqual((result.returncode, result.stderr), (0, ""))
        self.assertEqual(result.stdout, (
            "opus-5 (n=3, proposed from 3): normal 4–4, hidden 3–3, methods across modules none, in one module 3–3\n"
            "sol-1 (n=3, proposed from 3): normal 4–4, hidden 3–3, methods across modules none, in one module 3–3\n"))


if __name__ == "__main__":
    unittest.main()
