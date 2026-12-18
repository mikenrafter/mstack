"""Review-round declaration history is optional and aggregated across a repository."""
import contextlib
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest import mock

from test_review_ledger import rl
from test_review_ledger_v2 import V2, BELOW, CHANGES


DECL = {'path': 'lib/a.py', 'kind': 'method', 'name': 'A.read', 'added': 2, 'deleted': 1}


class Hotspots(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.repo = self.root / 'repo'
        self.repo.mkdir()
        (self.repo / '.git').mkdir()
        self.research = self.root / 'repo.research'
        self.research.mkdir()

    def ledger(self, name, rounds, repo=None):
        path = self.research / name
        path.write_text(json.dumps({'schema': 2, 'repo': str(repo or self.repo), 'rounds': rounds}))
        return path

    def call(self, *args):
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            rl.main(list(map(str, args)))
        return output.getvalue()

    def test_repo_ranking_counts_rounds_not_duplicate_rows_and_filters_repo(self):
        # why: brittle code repeats across ledgers; duplicate rows must not inflate round counts.
        # catches: missing conventional ledger filenames. [patch: skills/build-loop/scripts/tests/mutations/hotspots-names.patch]
        self.ledger('early-review-ledger.json', [{'n': 1, 'date': '2026-12-01', 'changed_decls': [DECL, DECL]},
                                         {'n': 2, 'date': '2026-12-02'}])
        selected = self.ledger('later.ledger.json', [
            {'n': 3, 'date': '2026-12-03', 'changed_decls': [dict(DECL, added=4, deleted=0),
                dict(DECL, name='B.once', added=50, deleted=0)]}])
        self.ledger('foreign.ledger.json', [{'n': 99, 'changed_decls': [DECL]}], self.root / 'other')
        (self.research / 'broken.ledger.json').write_text('{')
        expected = [{'path': 'lib/a.py', 'kind': 'method', 'name': 'A.read', 'rounds': 2,
                     'lines': 7, 'last': '3'},
                    {'path': 'lib/a.py', 'kind': 'method', 'name': 'B.once', 'rounds': 1,
                     'lines': 50, 'last': '3'}]
        self.assertEqual(json.loads(self.call('hotspots', '--repo', self.repo, '--json')), expected)
        self.assertEqual(self.call('hotspots', '--ledger', selected, '--top', '1'),
                         'lib/a.py:A.read  rounds=2  lines=7  last=3\n')

    def test_selected_ledger_outside_research_and_brief_top_three(self):
        # why: ledgers can live beside their handoff files, outside the sibling research directory.
        # catches: omitting the selected ledger or failing to carry hotspots into reviewer briefs.
        ledger = V2(self)
        stored = ledger.data()
        stored['repo'] = str(self.repo)
        stored['rounds'] = []
        Path(ledger.path).write_text(json.dumps(stored))
        self.ledger('history.ledger.json', [{'n': 2, 'changed_decls': [DECL,
            dict(DECL, name='B.two'), dict(DECL, name='C.three'), dict(DECL, name='D.four')]}])
        expected = ('Review hotspots (changed review rounds):\n'
                    'lib/a.py:A.read  rounds=1  lines=3  last=2\n'
                    'lib/a.py:B.two  rounds=1  lines=3  last=2\n'
                    'lib/a.py:C.three  rounds=1  lines=3  last=2')
        self.assertTrue(ledger.run('brief').rstrip().endswith(expected))
        stored['rounds'] = [{'n': 7, 'changed_decls': [dict(DECL, name='Outside')]}]
        Path(ledger.path).write_text(json.dumps(stored))
        rows = json.loads(self.call('hotspots', '--ledger', ledger.path, '--json'))
        self.assertEqual(len(rows), 5)

    def test_measured_fix_stores_declarations_on_round_with_exact_range(self):
        # why: collection must be on the persisted round, and use the same range as line budgeting.
        # catches: exposing hotspots only in memory or comparing against HEAD instead of the review SHA.
        ledger = V2(self)
        stored = ledger.data()
        stored['repo'] = str(self.repo)
        Path(ledger.path).write_text(json.dumps(stored))
        ledger.rnd_ok('before', CHANGES, 'sol', 'sonnet')
        total = dict(code=2, comments=0, body_blanks=0, docs=0, other=0, credited=2)
        def checkset(command, **kwargs):
            payload = [DECL] if command[1] == 'changed-decls' else {'total': total}
            return mock.Mock(returncode=0, stdout=json.dumps(payload), stderr='')
        with mock.patch.object(rl.subprocess, 'run', side_effect=checkset) as run:
            ledger.rnd_ok('after', BELOW, 'opus', 'sonnet')
        self.assertEqual(ledger.data()['rounds'][-1]['changed_decls'], [DECL])
        self.assertEqual(ledger.data()['schema'], 2)
        run.assert_any_call(['checkset', 'changed-decls', '--repo', str(self.repo),
                             '--base', 'before', '--head', 'after', '--json'], capture_output=True, text=True)

    def test_missing_checkset_warns_once_and_old_rounds_remain_readable(self):
        # why: optional measurements cannot break review scheduling on an unprovisioned host.
        # catches: calling checkset twice after its executable is already known missing.
        led = {'schema': 2, 'repo': str(self.repo), 'rounds': [{'n': 1, 'sha': 'a', 'approach': 1}],
               'approach': 1, 'findings': {}}
        with mock.patch.object(rl.subprocess, 'run', side_effect=FileNotFoundError('checkset')) as run:
            output = io.StringIO()
            with contextlib.redirect_stdout(output):
                self.assertIsNone(rl.measure_fix(led, 'b'))
        self.assertEqual(run.call_count, 1)
        self.assertEqual(output.getvalue().count('warning:'), 1)
        path = self.ledger('old.ledger.json', [{'n': 1}])
        self.assertEqual(self.call('hotspots', '--ledger', path, '--json'), '[]\n')

    def test_malformed_optional_history_is_skipped_without_hiding_valid_rows(self):
        # why: one corrupt optional row must not make repo history or briefs unreadable.
        # catches: accepting arbitrary JSON shapes as declaration records or round lists.
        self.ledger('valid.ledger.json', [{'n': 1, 'changed_decls': [DECL,
            dict(DECL, kind=[]), dict(DECL, added=True), dict(DECL, deleted=-1)]}])
        self.ledger('bad.ledger.json', None)
        rows = json.loads(self.call('hotspots', '--repo', self.repo, '--json'))
        self.assertEqual(rows, [dict(path='lib/a.py', kind='method', name='A.read',
                                     rounds=1, lines=3, last='1')])

    def test_linked_worktree_ledger_belongs_to_the_main_repository(self):
        # why: review rounds from separate worktrees must contribute to the project's history.
        # catches: comparing checkout paths rather than shared repository identity.
        import subprocess
        subprocess.run(['git', '-C', str(self.repo), 'init', '-q'], check=True, capture_output=True)
        subprocess.run(['git', '-C', str(self.repo), '-c', 'user.name=Fixture',
                        '-c', 'user.email=fixture@example.invalid', 'commit', '--allow-empty',
                        '-qm', 'base'], check=True, capture_output=True)
        worktree = self.root / 'repo.worktrees' / 'review'
        subprocess.run(['git', '-C', str(self.repo), 'worktree', 'add', '-qb', 'review', str(worktree)],
                       check=True, capture_output=True)
        self.ledger('worktree-review-ledger.json', [{'n': 4, 'changed_decls': [DECL]}], worktree)
        rows = json.loads(self.call('hotspots', '--repo', self.repo, '--json'))
        self.assertEqual(rows, [dict(path='lib/a.py', kind='method', name='A.read',
                                     rounds=1, lines=3, last='4')])
