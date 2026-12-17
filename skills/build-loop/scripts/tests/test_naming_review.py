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
