import re
import tempfile
import unittest
from importlib.machinery import SourceFileLoader
from pathlib import Path

guard = SourceFileLoader("rss_guard", str(Path(__file__).resolve().parents[1] / "rss-guard")).load_module()
UID = 1000


class RssGuardTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.proc = Path(temporary.name) / "proc"
        self.proc.mkdir()
        self.log = Path(temporary.name) / "state" / "guard.log"
        self.killed = []
        self.available_mb = 4000

    def process(self, pid, cmdline, rss_mb, uid=UID):
        folder = self.proc / str(pid)
        folder.mkdir()
        (folder / "cmdline").write_text(cmdline.replace(" ", "\0") + "\0")
        (folder / "status").write_text("Name:\tx\nUid:\t%d\t%d\nVmRSS:\t%d kB\n" % (uid, uid, rss_mb * 1024))

    def run_pass(self, watches, floor_mb=400):
        (self.proc / "meminfo").write_text("MemAvailable:   %d kB\n" % (self.available_mb * 1024))
        parsed = [guard.parse_watch(text) for text in watches]
        return guard.one_pass(parsed, floor_mb, self.log, proc=self.proc, uid=UID,
                              kill=lambda pid, sig: self.killed.append(pid), own_pid=1,
                              now=lambda fmt: "T ")

    def test_kills_only_matches_over_their_limit(self):
        # Why: each watch carries its own limit.
        # catches: one global limit, or killing a match under its limit
        self.process(10, "/x/flutter_tester --a", 3000)
        self.process(11, "/x/flutter_tester --b", 2000)
        self.process(12, "/usr/bin/dart test foo", 3000)
        self.run_pass(["(^|/)flutter_tester( |$)=2500", "(^|/)dart .*test=4000"])
        self.assertEqual(self.killed, [10])
        self.assertIn("killed 10 rss=3072000kB limit=2500MB", self.log.read_text())

    def test_never_touches_agent_or_server_processes(self):
        # Why: a broad --watch must not take down the session or its server.
        # catches: matching claude, codex, t3code, apps/server, tailscaled or the guard itself
        for pid, name in enumerate(["claude", "codex", "antigravity", "libexec/t3code",
                                    "apps/server/dist", "t3code-desktop",
                                    "uw-daemon", "tailscaled", "rss-guard", "Claude-Code"], 20):
            self.process(pid, "node /opt/%s/run.js vitest" % name, 9000)
        self.process(45, "node /nix/store/x-t3code-0.1.13/libexec/t3code/apps/server/dist/bin.mjs serve", 9000)
        self.process(40, "node /srv/app/node_modules/vitest/worker.js", 9000)
        self.run_pass(["vitest=100"])
        self.assertEqual(self.killed, [40])

    def test_vitest_in_a_t3code_checkout_is_matched_but_the_server_is_not(self):
        # Why: the js preset exists mainly for t3code's own vitest workers.
        # catches: excluding every command line that mentions t3code
        self.process(80, "node /home/mini/Documents/repos/t3code/node_modules/vitest/dist/worker.js", 9000)
        self.process(81, "node /nix/store/x-t3code-0.1.13/libexec/t3code/apps/server/dist/bin.mjs serve vitest", 9000)
        self.process(82, "node /home/mini/Documents/repos/t3code/apps/server/node_modules/vitest/w.js", 9000)
        self.run_pass(["(^|/)node(js)? .*(vitest|jest)=2500"])
        self.assertEqual(sorted(self.killed), [80, 82])

    def test_other_users_processes_are_ignored(self):
        # Why: the guard may only act on its own user's processes.
        # catches: killing a process owned by someone else
        self.process(50, "node vitest", 9000, uid=0)
        self.run_pass(["vitest=100"])
        self.assertEqual(self.killed, [])

    def test_floor_kills_largest_match_including_unlimited(self):
        # Why: many medium processes can exhaust memory with none over its limit.
        # catches: ignoring the floor, killing a non-match, or skipping limit-0 matches
        self.available_mb = 300
        self.process(60, "dart frontend_server.snapshot", 1300)
        self.process(61, "/x/flutter_tester", 800)
        self.process(62, "node unrelated.js", 5000)
        self.run_pass(["frontend_server=0", "flutter_tester=2500"])
        self.assertEqual(self.killed, [60])
        self.assertIn("floor:", self.log.read_text())

    def test_floor_not_breached_kills_nothing(self):
        # Why: limit-0 matches are only floor candidates.
        # catches: treating 0 as a zero-byte limit
        self.process(70, "dart frontend_server.snapshot", 1300)
        self.run_pass(["frontend_server=0"])
        self.assertEqual(self.killed, [])

    def test_presets_match_flutter_and_js_workers(self):
        # Why: the shipped presets are the documented defaults.
        # catches: a preset regex that no longer matches its process
        flutter = [guard.parse_watch(s)[0] for s in guard.PRESETS["flutter"]]
        js = guard.parse_watch(guard.PRESETS["js"][0])[0]
        self.assertTrue(flutter[0].search("/nix/store/x/bin/cache/artifacts/engine/flutter_tester --a"))
        self.assertTrue(flutter[1].search("/x/dart test/foo_test.dart"))
        self.assertTrue(js.search("node /w/node_modules/vitest/dist/worker.js"))
        self.assertTrue(js.search("/usr/bin/node /w/node_modules/jest-worker/child.js"))
        self.assertFalse(js.search("node server.js"))

    def test_bad_watch_is_rejected(self):
        with self.assertRaises(ValueError):
            guard.parse_watch("no-limit")


if __name__ == "__main__":
    unittest.main()
