"""Compaction restores the estimator workflow only for build-loop sessions."""
import json
from pathlib import Path
import subprocess
import tempfile
import unittest

class CompactReminder(unittest.TestCase):
    def test_first_injected_message_restores_estimates(self):
        hook=Path(__file__).resolve().parents[1]/'build-loop-compact-reminder'
        with tempfile.TemporaryDirectory() as root:
            transcript=Path(root)/'session.jsonl'
            transcript.write_text('skills/build-loop/SKILL.md\n')
            run=subprocess.run([str(hook)],input=json.dumps({'transcript_path':str(transcript)}),text=True,capture_output=True,check=True)
            message=json.loads(run.stdout)['hookSpecificOutput']['additionalContext']
            self.assertTrue(message.startswith('REREAD agentpace'))
            self.assertIn('dispatch receipt',message)
            self.assertIn('P50/P80',message)
            transcript.write_text('ordinary session\n')
            run=subprocess.run([str(hook)],input=json.dumps({'transcript_path':str(transcript)}),text=True,capture_output=True,check=True)
            self.assertEqual(run.stdout,'')
