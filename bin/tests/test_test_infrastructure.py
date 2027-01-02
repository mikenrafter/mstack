"""Regression coverage for the test drivers' process and failure boundaries."""
import ast
import importlib.util
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tests"))
from cli_support import run_cli


class Infrastructure(unittest.TestCase):
    def runner(self, sources, *, extra_empty=False, deadline=None):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            good = root / "good"
            good.mkdir()
            for name, source in sources.items():
                (good / name).write_text(source)
            command = [sys.executable, "-I", str(ROOT / "tests/run_suites.py"), str(good)]
            if extra_empty:
                empty = root / "empty"
                empty.mkdir()
                command.append(str(empty))
            env = dict(os.environ)
            if deadline:
                env["MSTACK_PREPUSH_CLASS_TIMEOUT"] = str(deadline)
            return subprocess.run(command, env=env, capture_output=True, text=True, timeout=8)

    def test_empty_directory_blocks_alone_and_beside_good_tests(self):
        for sources, extra in [({}, False), ({"test_good.py": "import unittest\nclass Good(unittest.TestCase):\n def test_ok(self): pass\n"}, True)]:
            with self.subTest(extra=extra):
                result = self.runner(sources, extra_empty=extra)
                self.assertNotEqual(result.returncode, 0)
                self.assertIn("inconclusive: no tests found in", result.stderr)
                self.assertIn("push blocked", result.stderr)

    def test_classes_preserve_module_fixtures(self):
        source = '''import unittest
events = []
def setUpModule(): events.append('setup')
def tearDownModule():
 if events != ['setup', 'a', 'b']: raise AssertionError(events)
class A(unittest.TestCase):
 def test_a(self): events.append('a')
class B(unittest.TestCase):
 def test_b(self): events.append('b')
'''
        result = self.runner({"test_fixture.py": source})
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("2 tests", result.stderr)

    def test_dead_worker_names_unfinished_classes_and_blocks(self):
        result = self.runner({"test_dead.py": "import os,unittest\ndef setUpModule(): pass\nclass Dead(unittest.TestCase):\n def test_die(self): os._exit(17)\nclass Pending(unittest.TestCase):\n def test_wait(self): import time; time.sleep(.3)\n"})
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("inconclusive: a test worker died", result.stderr)
        self.assertIn("Dead", result.stderr)
        self.assertIn("Pending", result.stderr)
        self.assertIn("push blocked", result.stderr)

    def test_summary_reports_skip_count_and_reasons(self):
        result = self.runner({"test_skip.py": "import unittest\nclass Skips(unittest.TestCase):\n @unittest.skip('fixture unavailable')\n def test_a(self): pass\n @unittest.skip('optional backend absent')\n def test_b(self): pass\n"})
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("2 skipped", result.stderr)
        self.assertIn("fixture unavailable", result.stderr)
        self.assertIn("optional backend absent", result.stderr)

    def test_class_deadline_blocks_without_waiting_for_main(self):
        result = self.runner({"test_sleep.py": "import unittest,time\nclass Slow(unittest.TestCase):\n def test_sleep(self): time.sleep(2)\n"}, deadline=.1)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("class deadline", result.stderr)
        self.assertIn("Slow", result.stderr)
        self.assertIn("push blocked", result.stderr)

    def test_in_process_deadline_interrupts_and_restores_timer(self):
        import signal
        with tempfile.TemporaryDirectory() as temporary:
            script = Path(temporary) / "slow.py"
            script.write_text("import time\ndef main(): time.sleep(.3)\n")
            before = signal.getsignal(signal.SIGALRM)
            with self.assertRaises(subprocess.TimeoutExpired):
                run_cli([str(script)], timeout=.03, capture_output=True, text=True)
            self.assertEqual(signal.getsignal(signal.SIGALRM), before)
            self.assertEqual(signal.getitimer(signal.ITIMER_REAL), (0.0, 0.0))

    def test_repo_case_has_a_class_docstring(self):
        tree = ast.parse((ROOT / "skills/build-loop/scripts/tests/test_review_ledger.py").read_text())
        node = next(n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == "RepoCase")
        self.assertIsNotNone(ast.get_docstring(node))


class RefusalCoverage(unittest.TestCase):
    def check(self, directory, module_name, class_name, method):
        path = ROOT / directory
        sys.path.insert(0, str(path))
        spec = importlib.util.spec_from_file_location(module_name, path / (module_name + ".py"))
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        codes = []
        original = subprocess.run
        def record(*args, **kwargs):
            result = original(*args, **kwargs)
            codes.append(result.returncode)
            return result
        result = unittest.TestResult()
        with mock.patch.object(module.subprocess, "run", side_effect=record):
            getattr(module, class_name)(method).run(result)
        self.assertTrue(result.wasSuccessful(), result.errors + result.failures)
        self.assertTrue(any(code != 0 for code in codes), "no real-process refusal was exercised")

    def test_pr_body_refuses_in_a_real_process(self):
        self.check("skills/pr-stacks/scripts/tests", "test_pr_body_check", "PrBodyCheckTests", "test_draft_reason")

    def test_ui_brief_refuses_in_a_real_process(self):
        self.check("skills/build-loop/scripts/tests", "test_ui_brief_check", "UiBriefCheck", "test_mockup_only_brief_fails")

    def test_dequirk_refuses_in_a_real_process(self):
        self.check("skills/build-loop/scripts/tests", "test_dequirk_check", "DequirkCheck", "test_placeholder_requires_fixed_words_in_order")
