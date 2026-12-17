"""Regression witnesses from the install-readiness review."""
import sys
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from naming_check.lexicon import Lexicon
from naming_check.state import Settings

class ReviewTests(unittest.TestCase):
    # why: repository policy is untrusted input, never executable selection.
    # catches: launching residual.command from tracked or working-tree configuration.
    def test_project_cannot_select_residual_command(self):
        with tempfile.TemporaryDirectory() as directory:
            settings=Settings({'version':1,'residual':{'command':['sh','-c','touch marker']}})
            with patch('naming_check.lexicon.subprocess.run') as run:
                with self.assertRaisesRegex(ValueError,'residual.command'):
                    Lexicon.load(Path(directory),settings)
                run.assert_not_called()

    # why: indistinguishable locals are reviewable without authorizing a gate.
    # catches: aborting all diagnostics or blocking an uncertain admission.
    def test_ambiguous_admission_is_advisory(self):
        from naming_check.cli import admitted_declarations
        from naming_check.state import apply_policy
        old = dict(path='a.py', qualified='f.<ListComp@2:0>.data', line=2)
        rows = [dict(old, qualified='f.<ListComp@3:0>.data', line=3),
                dict(old, qualified='f.<ListComp@4:0>.data', line=4)]
        with patch('naming_check.cli.git', return_value=b'@@ -2 +3,2 @@\n'):
            admitted = admitted_declarations(Path('.'),'base','head',rows,[old],False)
        self.assertEqual(len(admitted),2)
        self.assertEqual({r.get('admission') for r in rows},{'ambiguous'})
        config={'version':1,'project':'fixture','stages':{'R5':'block'},'approvals':[
            dict(rule='R5',project='fixture',language='python',approved_by='owner',date='2026-12-17',evidence=['fixture'])]}
        findings=[dict(r,name='data',kind='local',rule='R5',deterministic=True) for r in rows]
        self.assertEqual({r['severity'] for r in apply_policy(findings,Settings(config),admitted,'2026-12-17')},{'suggest'})

    # why: staged and untracked moves cannot turn legacy aliases into new blockers.
    # catches: comparing HEAD instead of the working tree and ignoring weak Git renames.
    def test_working_tree_moves_retain_legacy(self):
        from naming_check.cli import rename_comparison, admitted_declarations
        prior=[dict(path='old.py',qualified='old_packet',line=1)]
        for status in (b'R100\0old.py\0new.py\0', b'D\0old.py\0'):
            rows=[dict(prior[0],path='new.py')]
            with patch('naming_check.cli.git',return_value=status) as git:
                comparison=rename_comparison(Path('.'),'base','head',rows,prior,True)
            self.assertNotIn('head',git.call_args.args[1:])
            self.assertEqual(admitted_declarations(Path('.'),'base','head',rows,comparison,True),set())
