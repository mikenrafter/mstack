"""The review-ledger CLI and its T3 panel writer."""
import json
import os
import queue
import re
import subprocess
import sys
import tempfile
import threading
import time
import unittest
import xml.etree.ElementTree as ET
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "review-ledger"
ENV_KEYS = ("T3_PANEL_URL", "T3_THREAD_ID", "T3_PANEL_TOKEN")
SNAPSHOT = re.compile(r'<script type="application/json" id="review-snapshot">(.*?)</script>', re.S)
FIRST = """\
SCORE[security]: 6/10
SCORE[testability]: 7/10
VERDICT: CHANGES
S1 [should] stale status
S2 [nit] label spacing </script><em>note</em>
"""
SECOND = """\
SCORE[security]: 8/10
SCORE[testability]: 7/10
VERDICT: CHANGES
S1 resolved
S3 [should] missing event
S4 [blocker] lost update
"""


class ReviewLedgerPanels(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.ledger = Path(directory.name) / "example.json"
        self.ledger.write_text(json.dumps({
            "bar": 8, "concerns": {"security": 8, "testability": 7}, "approach": 1,
            "rounds": [], "findings": {},
        }))
        self.env = {key: value for key, value in os.environ.items() if key not in ENV_KEYS}
        self.requests = queue.Queue()
        self.disconnected = queue.Queue()

    def cli(self, *args):
        return subprocess.run([sys.executable, str(SCRIPT), "-l", str(self.ledger), *args],
                              env=self.env, capture_output=True, text=True, timeout=5)

    def record(self, reply, reviewer="sol"):
        path = self.ledger.with_name("reply.txt")
        path.write_text(reply)
        result = self.cli("round", "--tier", "1", "--reviewer", reviewer, "--sha", "abc",
                          "--reply", str(path))
        self.assertEqual(result.returncode, 0, result.stderr)
        return result

    def server(self, statuses=(200,), stall=False):
        requests = self.requests
        disconnected = self.disconnected
        responses = iter(statuses)

        class Handler(BaseHTTPRequestHandler):
            def do_PUT(self):
                body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
                received = time.monotonic()
                requests.put((self.path, self.headers["Authorization"], body, received))
                if stall:
                    self.connection.settimeout(4)
                    if self.rfile.read(1) == b"":
                        disconnected.put(time.monotonic() - received)
                    return
                status = next(responses, 200)
                self.send_response(status)
                if status == 429:
                    self.send_header("Retry-After", "1")
                self.end_headers()

            def log_message(self, *_args):
                pass

        server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        thread = threading.Thread(target=lambda: server.serve_forever(poll_interval=0.01), daemon=True)
        thread.start()

        def stop():
            server.shutdown()
            server.server_close()
            thread.join()

        self.addCleanup(stop)
        self.env.update(T3_PANEL_URL=f"http://127.0.0.1:{server.server_port}/",
                        T3_THREAD_ID="mock/thread", T3_PANEL_TOKEN="test-token")

    def put(self):
        try:
            return self.requests.get(timeout=3)
        except queue.Empty:
            self.fail("no PUT received")

    def test_export_draws_comparison_and_escapes_review_text(self):
        # why: the offline view must show which concern missed its bar and when a finding was fixed.
        # catches: puts the bar behind the rounds, colors an equal score amber, or inserts raw review text.
        self.record(FIRST)
        self.record(SECOND.replace("S1 resolved", ""))
        fix = self.cli("outcome", "S1", "fixed")
        self.assertEqual(fix.returncode, 0, fix.stderr)
        self.record(SECOND.replace("SCORE[testability]: 7", "SCORE[testability]: 6"))
        target = self.ledger.with_name("review.html")
        result = self.cli("html", str(target))
        self.assertEqual(result.returncode, 0, result.stderr)
        page = target.read_text()
        chart = ET.fromstring(re.search(r"<svg\b.*?</svg>", page, re.S).group())
        tag = "{http://www.w3.org/2000/svg}"
        labels = [label.text for label in chart.findall(tag + "text")]
        self.assertEqual([label for label in labels if "· bar " in label], ["8 · bar 8", "6 · bar 7"])
        outlines = [p for p in chart.findall(tag + "polygon") if "stroke-width" in p.attrib]
        self.assertEqual([p.get("stroke-width") for p in outlines[-4:-1]], ["1.2", "1.2", "2"])
        self.assertEqual(outlines[-1].get("stroke-dasharray"), "5 4")
        self.assertEqual([dot.get("fill").startswith("var(--warn,") for dot in chart.findall(tag + "circle")],
                         [False, True])
        self.assertIn("Fixed in R2 · stale status", page)
        self.assertIn("Should fix · missing event", page)
        self.assertIn("Nit · label spacing &lt;/script&gt;&lt;em&gt;note&lt;/em&gt;", page)
        snapshot = json.loads(SNAPSHOT.search(page).group(1))
        self.assertEqual(snapshot["rounds"][-1], {"name": "R3", "scores": [8, 6]})
        self.assertEqual(snapshot["findings"][1]["claim"], "label spacing </script><em>note</em>")
        self.assertEqual(page.count("</script>"), 1)

    def test_round_replaces_panel_and_exports_current_html(self):
        # why: the thread reads the current round and its own bars from the writer's PUT.
        # catches: sends the summary score for each concern or publishes a stale full view.
        self.server()
        self.record(FIRST)
        _, _, first_panel, _ = self.put()
        first_page = Path(first_panel["html"]["path"])
        first_snapshot = json.loads(SNAPSHOT.search(first_page.read_text()).group(1))
        self.assertEqual(first_snapshot["rounds"], [{"name": "R1", "scores": [6, 7]}])
        self.record(SECOND)
        path, auth, panel, _ = self.put()
        self.assertEqual((path, auth), ("/api/threads/mock%2Fthread/panels/review", "Bearer test-token"))
        self.assertEqual(panel["kind"], "review")
        self.assertEqual(panel["short"], "R2 meets bar")
        self.assertEqual(panel["placement"], {"bar": False, "inbox": False, "order": 40})
        self.assertEqual(panel["data"], {
            "axes": ["security", "testability"], "bar": [8, 7],
            "rounds": [{"name": "R1", "scores": [6, 7]}, {"name": "R2", "scores": [8, 7]}],
            "open": 2,
        })
        self.assertTrue(first_page.is_absolute())
        self.assertEqual(first_page.parent, self.ledger.parent)
        self.assertEqual(first_page.suffix, ".html")
        second_page = Path(panel["html"]["path"])
        self.assertEqual(second_page.parent, self.ledger.parent)
        self.assertNotEqual(second_page, first_page)
        self.assertEqual(json.loads(SNAPSHOT.search(first_page.read_text()).group(1)), first_snapshot)
        snapshot = json.loads(SNAPSHOT.search(second_page.read_text()).group(1))
        self.assertEqual(snapshot["rounds"], panel["data"]["rounds"])
        self.assertEqual(snapshot["open"], 2)

    def test_incomplete_panel_environment_leaves_round_local(self):
        # why: the writer needs a thread-scoped credential before exporting or sending.
        # catches: sends the panel even when the session's token is missing.
        self.server()
        del self.env["T3_PANEL_TOKEN"]
        self.record(FIRST)
        self.assertEqual(json.loads(self.ledger.read_text())["rounds"][0]["n"], 1)
        self.assertEqual((self.requests.empty(), list(self.ledger.parent.glob("*.html"))), (True, []))
        self.env["T3_PANEL_TOKEN"] = "test-token"
        self.record(SECOND)
        self.assertEqual(self.put()[2]["data"]["rounds"][-1]["name"], "R2")

    def test_refused_put_does_not_fail_the_round(self):
        # why: a T3 server error must leave the saved round usable.
        # catches: publishes before saving or propagates the network failure to the CLI.
        self.server(statuses=(503,))
        result = self.record(FIRST)
        self.assertEqual(self.put()[2]["data"]["rounds"], [{"name": "R1", "scores": [6, 7]}])
        self.assertEqual(json.loads(self.ledger.read_text())["rounds"][0]["n"], 1)
        self.assertNotIn("test-token", result.stdout + result.stderr)

    def test_stalled_put_times_out_in_background(self):
        # why: a server that never answers must neither hold the CLI nor keep its connection open.
        # catches: calls the HTTP client synchronously or leaves its default unbounded timeout.
        self.server(stall=True)
        start = time.monotonic()
        result = self.record(FIRST)
        # Under 1.5 s still proves the CLI did not wait for the 2 s worker timeout; 1 s failed on a loaded host.
        self.assertLess(time.monotonic() - start, 1.5)
        self.assertIn("NEXT:", result.stdout)
        self.assertEqual(self.put()[2]["data"]["rounds"][0]["name"], "R1")
        try:
            elapsed = self.disconnected.get(timeout=3)
        except queue.Empty:
            self.fail("worker kept the stalled connection open")
        self.assertAlmostEqual(elapsed, 2, delta=0.35)

    def test_rate_limit_retries_after_backoff(self):
        # why: a rate response is temporary and retrying at once can repeat the refusal.
        # catches: retries a 429 immediately or never retries it.
        self.server(statuses=(429, 200))
        self.record(FIRST)
        _, _, first, received = self.put()
        _, _, retry, retried = self.put()
        self.assertEqual(retry, first)
        self.assertGreaterEqual(retried - received, 1)

    def test_replayed_worker_skips_the_same_panel(self):
        # why: repeating a completed publication needlessly spends rate budget and replaces a registered inode.
        # catches: sends the same wire body again when the publisher is invoked twice for a round.
        self.server()
        self.record(FIRST)
        _, _, panel, _ = self.put()
        page = Path(panel["html"]["path"])
        inode = page.stat().st_ino
        replay = subprocess.run([sys.executable, str(SCRIPT), "--publish-review-panel", str(self.ledger), "1"],
                                env=self.env, capture_output=True, text=True, timeout=5)
        self.assertEqual(replay.returncode, 0, replay.stderr)
        self.assertTrue(self.requests.empty())
        self.assertEqual(page.stat().st_ino, inode)
        self.record(SECOND)
        self.assertEqual(self.put()[2]["data"]["rounds"][-1]["name"], "R2")

    def test_page_renamed_over_with_an_unchanged_body_is_sent_once_more(self):
        # why: the server pins the page's inode at PUT and answers 404 once it changes.
        # catches: skips on an unchanged body alone, leaving a replaced page unregistered.
        self.server()
        self.record(FIRST)
        _, _, panel, _ = self.put()
        page = Path(panel["html"]["path"])
        swap = page.with_name("swap.tmp")
        swap.write_bytes(page.read_bytes())
        before = page.stat().st_ino
        swap.replace(page)
        self.assertNotEqual(page.stat().st_ino, before)
        for sent in (1, 0):
            replay = subprocess.run([sys.executable, str(SCRIPT), "--publish-review-panel", str(self.ledger), "1"],
                                    env=self.env, capture_output=True, text=True, timeout=5)
            self.assertEqual(replay.returncode, 0, replay.stderr)
            if sent:
                self.assertEqual(self.put()[2], panel)
            self.assertTrue(self.requests.empty())

    def test_wire_projection_caps_counts_and_utf16_lengths(self):
        # why: a long ledger and a non-BMP reviewer name still need a decodable panel.
        # catches: slices Python code points as UTF-16 units or sends every axis and round.
        ledger = json.loads(self.ledger.read_text())
        ledger["concerns"].update(dict.fromkeys(
            ["legibility", "architecture", "concurrency", "durability",
             "performance", "compatibility", "observability"], 8))
        ledger["rounds"] = [
            {"n": number, "tier": 1, "approach": 1, "score": 7} for number in range(1, 8)
        ]
        ledger["findings"] = {
            f"S{number}": {"severity": "should", "status": "open", "claim": "needs work"}
            for number in range(1, 1001)
        }
        self.ledger.write_text(json.dumps(ledger))
        self.server()
        self.record("SCORE: 11/10\nVERDICT: CHANGES", reviewer="⏱" + "🐍" * 60)
        _, _, panel, _ = self.put()
        data = panel["data"]
        self.assertEqual(len(data["axes"]), 8)
        self.assertEqual([round_["name"] for round_ in data["rounds"]],
                         ["R3", "R4", "R5", "R6", "R7", "R8"])
        self.assertEqual(data["rounds"][0]["scores"], [7] * 8)
        self.assertEqual(data["rounds"][-1]["scores"], [10] * 8)
        self.assertEqual(data["open"], 999)
        self.assertTrue(panel["detail"].endswith("…"))
        self.assertIn("⏱🐍", panel["detail"])
        self.assertLessEqual(len(panel["detail"].encode("utf-16-le")) // 2, 120)
