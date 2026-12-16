import importlib.machinery
import importlib.util
from pathlib import Path
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / 'placement'


class PlacementTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        loader = importlib.machinery.SourceFileLoader('placement', str(SCRIPT))
        spec = importlib.util.spec_from_loader(loader.name, loader)
        cls.module = importlib.util.module_from_spec(spec)
        loader.exec_module(cls.module)

    def test_contention_routes_to_verified_boat_capacity(self):
        # WHY: a queued job matters even with nothing running; finished jobs do not.
        # catches: checking only running jobs or counting completed history
        for states, destination, counts in [
            ([], 'local', '0 running, 0 queued'),
            (['completed', 'failed'], 'local', '0 running, 0 queued'),
            (['running'], 'boat bx_test', '1 running, 0 queued'),
            (['queued'], 'boat bx_test', '0 running, 1 queued'),
            (['running', 'queued', 'queued'], 'boat bx_test', '1 running, 2 queued'),
        ]:
            with self.subTest(states=states):
                line = self.module.recommend([{'state': s} for s in states],
                                             'void', 'bx_test', None, None)
                self.assertEqual(line, f'placement: {destination} (local qex: {counts}; all active jobs counted)')

    def test_every_qex_state_is_classified(self):
        # WHY: qex reports 11 states (`qex list --state bogus` lists them); an
        # unknown terminal state must not block dispatch, and `starting` is active.
        # catches: a partial state list (killed/timeout/oom/expired refused) or
        # treating `starting` as finished
        for terminal in ['completed', 'failed', 'killed', 'timeout', 'expired', 'oom', 'cancelled', 'skipped']:
            with self.subTest(terminal=terminal):
                self.assertEqual(self.module.recommend([{'state': terminal}], 'void', 'bx_test', None, None),
                                 'placement: local (local qex: 0 running, 0 queued; all active jobs counted)')
        self.assertEqual(self.module.recommend([{'state': 'starting'}, {'state': 'killed'}], 'void', 'bx_test', None, None),
                         'placement: boat bx_test (local qex: 1 running, 0 queued; all active jobs counted)')

    def test_incapable_host_never_defaults_local(self):
        # WHY: an idle queue cannot make an unknown or low-RAM host capable.
        # catches: using queue idleness as the only local eligibility test
        for host in ['nixed', 'sonic', 'dallas-out', 'unknown']:
            with self.subTest(host=host):
                self.assertEqual(self.module.recommend([], host, 'bx_test', None, None),
                                 f'placement: boat bx_test (local qex: 0 running, 0 queued; all active jobs counted; host {host} is not capable)')

    def test_no_capacity_is_an_explicit_local_exception(self):
        # WHY: the capacity reason must survive into the receipt.
        # catches: quietly choosing local when Boat is unavailable
        self.assertEqual(self.module.recommend([{'state': 'queued'}], 'void', None,
                                              'daily starts reserved', None),
                         'placement: local (local qex: 0 running, 1 queued; all active jobs counted; Boat unavailable: daily starts reserved)')

    def test_orchestrator_override_keeps_the_measured_load(self):
        # WHY: device/state-copy exceptions need both evidence and load.
        # catches: override erasing the local contention receipt
        self.assertEqual(self.module.recommend([{'state': 'running'}], 'void', 'bx_test', None,
                                              'copy 12m > remaining wait 3m'),
                         'placement: local (local qex: 1 running, 0 queued; all active jobs counted; orchestrator exception: copy 12m > remaining wait 3m)')

    def test_unreadable_state_cannot_look_idle(self):
        # WHY: qex schema errors must stop placement rather than invent no load.
        # catches: defaulting missing state to completed or ignoring new active states
        for jobs in [{}, [{}], [{'state': 'new-active-state'}], [None]]:
            with self.subTest(jobs=jobs):
                with self.assertRaises(ValueError):
                    self.module.recommend(jobs, 'void', 'bx_test', None, None)

    def test_no_local_override_on_incapable_host(self):
        # WHY: a queue exception does not waive the existing host ban.
        # catches: handling exceptions before host eligibility
        with self.assertRaisesRegex(ValueError, 'capable'):
            self.module.recommend([], 'nixed', None, 'no credit', 'device attached')

    def test_cli_reads_live_qex_and_fails_closed(self):
        # WHY: a working policy is useless if its shipped command reads the wrong queue.
        # catches: dropping --json, suppressing qex errors, or treating malformed JSON as idle
        import json
        import os
        import subprocess
        import sys
        import tempfile
        with tempfile.TemporaryDirectory() as directory:
            fake = Path(directory) / 'qex'
            fake.write_text('#!/usr/bin/env python3\nimport os,sys\nassert sys.argv[1:] == ["list", "--json"]\nprint(os.environ["QUEUE"])\nsys.exit(int(os.environ.get("QUEUE_EXIT", "0")))\n')
            fake.chmod(0o755)
            env = dict(os.environ, PATH=directory + os.pathsep + os.environ['PATH'])
            runner = 'import socket,runpy,sys; socket.gethostname=lambda:"void"; sys.argv=[sys.argv[1]]+sys.argv[2:]; runpy.run_path(sys.argv[0],run_name="__main__")'
            for queue, exit_code, expected in [
                (json.dumps([{'state': 'queued'}]), '0', 0),
                ('invalid JSON', '0', 2),
                ('[]', '1', 2),
            ]:
                with self.subTest(queue=queue, exit_code=exit_code):
                    result = subprocess.run([sys.executable, '-c', runner, str(SCRIPT), '--boat', 'bx_test'],
                                            env=dict(env, QUEUE=queue, QUEUE_EXIT=exit_code),
                                            capture_output=True, text=True)
                    self.assertEqual(result.returncode, expected)
                    if expected == 0:
                        self.assertEqual(result.stdout, 'placement: boat bx_test (local qex: 0 running, 1 queued; all active jobs counted)\n')
                    else:
                        self.assertEqual(result.stdout, '')
                        self.assertIn('inspect qex info and qex list --json before dispatch', result.stderr)


if __name__ == '__main__':
    unittest.main()
