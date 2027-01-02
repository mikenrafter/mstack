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

    def test_class_deadline_stops_children_holding_stderr_open(self):
        import signal
        with tempfile.TemporaryDirectory() as temporary:
            pid_file = Path(temporary) / "child.pid"
            source = f"""import os,subprocess,sys,time,unittest
from pathlib import Path
class Slow(unittest.TestCase):
 def test_child(self):
  child = subprocess.Popen([sys.executable, '-c', 'import signal,time; signal.signal(signal.SIGTERM, signal.SIG_IGN); time.sleep(12.5)'])
  Path({str(pid_file)!r}).write_text(str(child.pid))
  time.sleep(12.5)
"""
            try:
                result = self.runner({"test_child.py": source}, deadline=.5)
                self.assertNotEqual(result.returncode, 0)
                self.assertIn("class deadline", result.stderr)
                self.assertIn("push blocked", result.stderr)
                state = subprocess.run(["ps", "-o", "stat=", "-p", pid_file.read_text()],
                                       capture_output=True, text=True, timeout=2).stdout.strip()
                self.assertTrue(not state or state.startswith("Z"), state)
            finally:
                if pid_file.exists():
                    try:
                        os.kill(int(pid_file.read_text()), signal.SIGKILL)
                    except ProcessLookupError:
                        pass

    def test_interrupt_stops_workers_and_their_children(self):
        import signal
        import time
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            source = """import os,subprocess,sys,time,unittest,signal
from pathlib import Path
def wait(name):
 signal.signal(signal.SIGTERM, signal.SIG_IGN)
 child = subprocess.Popen([sys.executable, '-c', 'import signal,time; signal.signal(signal.SIGINT, signal.SIG_IGN); signal.signal(signal.SIGTERM, signal.SIG_IGN); time.sleep(12.5)'])
 Path(__file__).with_name(name).write_text(f'{os.getpid()} {child.pid}')
 time.sleep(12.5)
class First(unittest.TestCase):
 def test_wait(self): wait('first.pid')
class Second(unittest.TestCase):
 def test_wait(self): wait('second.pid')
"""
            (root / "test_wait.py").write_text(source)
            process = subprocess.Popen([sys.executable, "-I", str(ROOT / "tests/run_suites.py"), str(root)],
                                       stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
                                       start_new_session=True,
                                       env={**os.environ, "MSTACK_PREPUSH_WORKERS": "2"})
            pids = []
            try:
                deadline = time.monotonic() + 5
                paths = [root / "first.pid", root / "second.pid"]
                while not all(path.exists() and path.read_text() for path in paths):
                    if time.monotonic() > deadline:
                        self.fail("both workers did not start")
                    time.sleep(.01)
                pids = [int(pid) for path in paths for pid in path.read_text().split()]
                os.killpg(process.pid, signal.SIGINT)
                _, stderr = process.communicate(timeout=4)
                self.assertNotEqual(process.returncode, 0)
                self.assertIn("push blocked", stderr)
                for pid in pids:
                    state = subprocess.run(["ps", "-o", "stat=", "-p", str(pid)],
                                           capture_output=True, text=True, timeout=2).stdout.strip()
                    self.assertTrue(not state or state.startswith("Z"), (pid, state))
            finally:
                for pid in [process.pid, *pids]:
                    try:
                        os.kill(pid, signal.SIGKILL)
                    except ProcessLookupError:
                        pass
                process.communicate(timeout=2)

    def test_termination_signals_stop_workers_and_children(self):
        import signal
        for signum in (signal.SIGTERM, signal.SIGHUP):
            with self.subTest(signal=signum), mock.patch.object(signal, "SIGINT", signum):
                self.test_interrupt_stops_workers_and_their_children()

    def test_inherited_ignored_hangup_stays_ignored(self):
        import signal
        import time
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            (root / "test_wait.py").write_text(
                "import time,unittest\nfrom pathlib import Path\n"
                "class Wait(unittest.TestCase):\n"
                " def test_wait(self):\n"
                "  Path(__file__).with_name('started').write_text('1')\n"
                "  time.sleep(1)\n")
            process = subprocess.Popen(
                [sys.executable, "-I", str(ROOT / "tests/run_suites.py"), str(root)],
                stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, start_new_session=True,
                preexec_fn=lambda: signal.signal(signal.SIGHUP, signal.SIG_IGN))
            try:
                deadline = time.monotonic() + 5
                while not (root / "started").exists():
                    if time.monotonic() > deadline:
                        self.fail("worker did not start")
                    time.sleep(.01)
                os.killpg(process.pid, signal.SIGHUP)
                _, stderr = process.communicate(timeout=6)
                self.assertEqual(process.returncode, 0, stderr)
                self.assertIn("1 tests", stderr)
            finally:
                if process.poll() is None:
                    os.killpg(process.pid, signal.SIGKILL)
                    process.communicate(timeout=2)

    def test_repeated_interrupt_does_not_interrupt_cleanup(self):
        import signal
        import time
        original = os.killpg
        def twice(pid, signum):
            original(pid, signum)
            time.sleep(.002)
            original(pid, signum)
        with mock.patch.object(os, "killpg", side_effect=twice):
            self.test_interrupt_stops_workers_and_their_children()

    @unittest.skipUnless(sys.platform == "linux", "Linux parent-death protection")
    def test_outer_deadline_stops_nested_workers_and_children(self):
        import signal
        import time
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            inner = root / "inner"
            outer = root / "outer"
            inner.mkdir()
            outer.mkdir()
            pid_file = root / "nested.pid"
            (inner / "test_inner.py").write_text(f"""import os,subprocess,sys,time,unittest
from pathlib import Path
class Inner(unittest.TestCase):
 def test_child(self):
  child=subprocess.Popen([sys.executable,'-c','import signal,time; signal.signal(signal.SIGTERM,signal.SIG_IGN); time.sleep(30)'])
  Path({str(pid_file)!r}).write_text(f'{{os.getpid()}} {{child.pid}}')
  time.sleep(30)
""")
            (outer / "test_outer.py").write_text(f"""import subprocess,sys,unittest
class Outer(unittest.TestCase):
 def test_nested(self):
  subprocess.run([sys.executable,'-I',{str(ROOT / 'tests/run_suites.py')!r},{str(inner)!r}],check=True)
""")
            process = subprocess.Popen([sys.executable, "-I", str(ROOT / "tests/run_suites.py"), str(outer)],
                                       stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
                                       env={**os.environ, "MSTACK_PREPUSH_CLASS_TIMEOUT": "2"})
            pids = []
            try:
                deadline = time.monotonic() + 5
                while not pid_file.exists() or not pid_file.read_text():
                    if time.monotonic() > deadline:
                        self.fail("nested worker did not start")
                    time.sleep(.01)
                pids = [int(pid) for pid in pid_file.read_text().split()]
                _, stderr = process.communicate(timeout=8)
                self.assertNotEqual(process.returncode, 0)
                self.assertIn("class deadline", stderr)
                for pid in pids:
                    state = subprocess.run(["ps", "-o", "stat=", "-p", str(pid)],
                                           capture_output=True, text=True, timeout=2).stdout.strip()
                    self.assertTrue(not state or state.startswith("Z"), (pid, state))
            finally:
                for pid in [process.pid, *pids]:
                    try:
                        os.kill(pid, signal.SIGKILL)
                    except ProcessLookupError:
                        pass
                process.communicate(timeout=2)

    @unittest.skipUnless(sys.platform == "linux", "Linux parent-death protection")
    def test_parent_death_protection_keeps_normal_workers_alive(self):
        source = """import ctypes,signal,time,unittest
class Alive(unittest.TestCase):
 def test_alive(self):
  signum=ctypes.c_int()
  self.assertEqual(ctypes.CDLL(None).prctl(2,ctypes.byref(signum),0,0,0),0)
  self.assertEqual(signum.value,signal.SIGKILL)
  time.sleep(.1)
class Next(Alive): pass
"""
        with mock.patch.dict(os.environ, {"MSTACK_PREPUSH_WORKERS": "1"}):
            result = self.runner({"test_alive.py": source})
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("2 tests", result.stderr)

    def test_dead_worker_preserves_completed_failure_output(self):
        import concurrent.futures
        from concurrent.futures.process import BrokenProcessPool
        import contextlib
        import io
        spec = importlib.util.spec_from_file_location("suite_runner", ROOT / "tests/run_suites.py")
        runner = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(runner)
        broken = concurrent.futures.Future()
        broken.set_exception(BrokenProcessPool("worker exited"))
        failed = concurrent.futures.Future()
        failed.set_result((1, 1, "AssertionError: completed failure survives", ["Failure.test_bad"],
                           .01, 0, (0, 0, 0), (0, 0, 0), .01, []))
        jobs = [{"index": index, "directory": "fixture", "pattern": "test_fixture.py",
                 "class": name} for index, name in enumerate(("Dead", "Failure"))]
        runner.SUITES[:] = [[type(job["class"], (), {})()] for job in jobs]
        pool = mock.Mock()
        pool.submit.side_effect = [broken, failed]
        pool._processes = {}
        output = io.StringIO()
        with mock.patch.object(runner, "prepare", return_value=jobs), \
             mock.patch.object(runner.concurrent.futures, "ProcessPoolExecutor", return_value=pool), \
             mock.patch.object(runner.concurrent.futures, "wait", return_value=([broken, failed], [])), \
             mock.patch.dict(os.environ, {"MSTACK_TEST_IDS_FILE": "", "MSTACK_TEST_TIMINGS_FILE": ""}), \
             contextlib.redirect_stderr(output):
            code = runner.main(["fixture"])
        text = output.getvalue()
        self.assertNotEqual(code, 0)
        self.assertIn("inconclusive: a test worker died", text)
        self.assertIn("AssertionError: completed failure survives", text)
        self.assertIn("fixture/test_fixture.py::Failure failed", text)
        self.assertNotIn("no result: fixture/test_fixture.py::Failure", text)
        self.assertIn("no result: fixture/test_fixture.py::Dead", text)
        self.assertIn("1 tests", text)
        source = """import os,unittest
class AFailure(unittest.TestCase):
 def test_bad(self): self.fail('completed failure survives')
class ZDead(unittest.TestCase):
 def test_die(self): os._exit(17)
"""
        with mock.patch.dict(os.environ, {"MSTACK_PREPUSH_WORKERS": "1"}):
            result = self.runner({"test_failure.py": source})
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("AssertionError: completed failure survives", result.stderr)
        self.assertIn("inconclusive: a test worker died", result.stderr)
        self.assertIn("no result:", result.stderr)
        self.assertNotRegex(result.stderr, r"no result: .*::AFailure")

    def test_no_directories_blocks(self):
        result = subprocess.run([sys.executable, "-I", str(ROOT / "tests/run_suites.py")],
                                capture_output=True, text=True, timeout=3)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("inconclusive: no tests found", result.stderr)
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
