"""Exercise the production lock seam against an independent HTTP peer."""
import contextlib
import fcntl
import http.server
import io
import json
import os
import runpy
import subprocess
import sys
import tempfile
import threading
import unittest
from pathlib import Path
from unittest.mock import patch

BIN = Path(__file__).resolve().parents[4] / 'bin/workq'


class ProjectionTest(unittest.TestCase):
    def setUp(self):
        self.workq = runpy.run_path(str(BIN))
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.path = str(Path(self.temporary.name) / 'queue')
        self.panel = {'version': 7, 'items': []}
        self.puts = []
        self.gets = 0
        self.conflict = False
        self.not_found = False
        self.too_large = False
        self.locked = []
        owner = self

        class Handler(http.server.BaseHTTPRequestHandler):
            def log_message(self, *args):
                pass

            def reply(self, status, body):
                self.send_response(status)
                self.end_headers()
                self.wfile.write(json.dumps(body).encode())

            def do_GET(self):
                owner.gets += 1
                owner.assertEqual(self.path, '/api/threads/thread-a/work-queue')
                owner.assertEqual(self.headers['Authorization'], 'Bearer test-token')
                self.reply(404 if owner.not_found else 200, owner.panel)

            def do_PUT(self):
                with open(Path(owner.path) / 'events.jsonl') as events:
                    try:
                        fcntl.flock(events, fcntl.LOCK_EX | fcntl.LOCK_NB)
                        owner.locked.append(False)
                    except BlockingIOError:
                        owner.locked.append(True)
                body = json.loads(self.rfile.read(int(self.headers['Content-Length'])))
                owner.puts.append(body)
                if owner.too_large:
                    self.reply(413, {"code": "panel.too-large"})
                elif owner.conflict:
                    owner.conflict = False
                    owner.panel['version'] += 1
                    self.reply(409, owner.panel)
                else:
                    owner.assertEqual(body['expectedVersion'], owner.panel['version'])
                    owner.panel = {'version': owner.panel['version'] + 1, 'items': body['items']}
                    self.reply(200, owner.panel)

        self.server = http.server.ThreadingHTTPServer(('127.0.0.1', 0), Handler)
        self.worker = threading.Thread(target=lambda: self.server.serve_forever(poll_interval=0.01), daemon=True)
        self.worker.start()
        self.addCleanup(self.stop)
        self.env = patch.dict(os.environ, T3_PANEL_URL=f'http://127.0.0.1:{self.server.server_port}',
                              T3_THREAD_ID='thread-a', T3_PANEL_TOKEN='test-token')
        self.env.start()
        self.addCleanup(self.env.stop)

    def stop(self):
        self.server.shutdown()
        self.server.server_close()
        self.worker.join()

    def queue(self):
        return self.workq['LockedQueue'](self.path, True, False)

    # catches: omitting the lock call site, reordering stable IDs, retaining filed inbox or dropped items.
    def test_mapping_inbox_idempotence_and_lock(self):
        with self.queue() as queue:
            queue.capture('Unfiled ask')
            queue.capture('Filed ask')
            for n, text in [(1, 'First'), (2, ' \ufeffSecond \n'), (3, 'Third'), (4, 'Dropped')]:
                queue.record('add', n=n, text=text, m='m2' if n == 2 else None)
            queue.record('start', n=2)
            queue.record('done', n=3)
            queue.record('drop', n=4)
            queue.record('move', n=2, after=0)
        self.assertEqual(self.panel['items'], [
            {'id': 'wq-2', 'text': 'Second', 'status': 'doing'},
            {'id': 'wq-1', 'text': 'First', 'status': 'todo'},
            {'id': 'wq-3', 'text': 'Third', 'status': 'done'},
            {'id': 'wq-m1', 'text': 'Unfiled ask', 'status': 'todo'},
        ])
        with self.queue():
            pass
        self.assertEqual(len(self.puts), 1)
        with self.queue() as queue:
            queue.record('nothing', m='m1')
            queue.record('reopen', n=3)
        self.assertEqual(self.panel['items'][-1], {'id': 'wq-3', 'text': 'Third', 'status': 'todo'})
        self.assertEqual(len(self.panel['items']), 3)
        self.assertEqual(self.locked, [True, True])

    # catches: blindly retrying a stale version or failing the local command on conflict.
    def test_conflict_rereads_once(self):
        self.conflict = True
        with self.queue() as queue:
            queue.record('add', n=1, text='Retry')
        self.assertEqual([p['expectedVersion'] for p in self.puts], [7, 8])
        self.assertEqual(self.gets, 2)
        self.assertEqual(self.panel['items'], [{'id': 'wq-1', 'text': 'Retry', 'status': 'todo'}])

    # catches: breaking offline work or printing a warning on every queue exit.
    def test_fallback_once_and_durable_local_writes(self):
        self.not_found = True
        stderr = io.StringIO()
        with contextlib.redirect_stderr(stderr):
            with self.queue() as queue:
                queue.record('add', n=1, text='Offline')
            with self.queue() as queue:
                queue.record('done', n=1)
        self.assertEqual(len(stderr.getvalue().splitlines()), 1)
        self.assertIn('"op": "done"', (Path(self.path) / 'events.jsonl').read_text())
        self.assertEqual(self.puts, [])

    def test_unreachable_and_missing_environment(self):
        self.not_found = False
        with self.queue() as queue:
            queue.record('add', n=1, text='Control')
        self.assertEqual(len(self.puts), 1)
        for origin in ['http://127.0.0.1:0', '']:
            with patch.dict(os.environ, T3_PANEL_URL=origin):
                with self.queue() as queue:
                    queue.record('done', n=1)
        self.assertEqual(len(self.puts), 1)

    # catches: syncing CLI mutations but leaving the shipped capture hook stale.
    def test_hook_capture(self):
        self.path = str(Path(self.temporary.name) / 'workq/hook-test')
        env = dict(os.environ, XDG_STATE_HOME=self.temporary.name, WORKQ_SESSION='hook-test',
                   T3CODE_THREAD_ID='thread-a', WORKQ_SCRIPT=str(BIN))
        result = subprocess.run([sys.executable, '-I', str(BIN.with_name('workq-hook'))],
            env=env, input=json.dumps({'session_id': 'hook-test',
            'hook_event_name': 'UserPromptSubmit', 'prompt': 'Please capture this request'}),
            capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.panel['items'], [
            {'id': 'wq-m1', 'text': 'Please capture this request', 'status': 'todo'}])
        self.assertEqual(len(self.puts), 1)

    # catches: replaying a contended capture locally without refreshing the T3 projection.
    def test_spill_replay_projects_once(self):
        with self.queue():
            pass
        (Path(self.path) / 'spill.jsonl').write_text(json.dumps({
            'op': 'capture', 'spill': 'pending-1', 'text': 'Contended ask', 't': 1234}) + '\n')
        with self.queue():
            pass
        self.assertEqual(self.panel['items'], [
            {'id': 'wq-m1', 'text': 'Contended ask', 'status': 'todo'}])
        self.assertEqual((Path(self.path) / 'spill.jsonl').read_bytes(), b'')
        with self.queue():
            pass
        self.assertEqual(len(self.puts), 1)

    # why: both regular items and full unfiled prompts overflowed the panel transport.
    def test_projection_bounds_text_without_truncating_local_queue(self):
        text = '  Full\n' + 'request ' * 400
        with self.queue() as queue:
            queue.record('add', n=1, text=text)
            queue.capture(text)
        expected = 'Full ' + ('request ' * 400)
        expected = expected[:199] + '…'
        self.assertEqual(self.panel['items'], [
            {'id': 'wq-1', 'text': expected, 'status': 'todo'},
            {'id': 'wq-m1', 'text': expected, 'status': 'todo'},
        ])
        with self.queue() as queue:
            self.assertEqual(queue.items[1]['text'], text)
            self.assertEqual(queue.unfiled()[0]['text'], text)
        self.assertEqual(len(self.puts), 1)

    # why: a refused remote projection must not discard the durable local mutation.
    def test_413_keeps_local_queue_and_reports_payload_limit(self):
        self.too_large = True
        stderr = io.StringIO()
        with contextlib.redirect_stderr(stderr):
            with self.queue() as queue:
                queue.record('add', n=1, text='Saved despite 413')
        self.assertEqual(stderr.getvalue(),
            'workq: T3 queue sync unavailable (HTTP 413: work-queue payload exceeds '
            "the server's request body limit); local queue saved.\n")
        self.assertEqual(len(self.puts), 1)
        self.assertEqual(self.panel, {'version': 7, 'items': []})
        self.too_large = False
        with self.queue() as queue:
            self.assertEqual(queue.items[1]['text'], 'Saved despite 413')
        self.assertEqual(self.panel['items'], [
            {'id': 'wq-1', 'text': 'Saved despite 413', 'status': 'todo'}])
