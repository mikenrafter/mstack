"""Naming workflow requirements that remain owned by mstack."""
from pathlib import Path
import unittest


class NamingWorkflow(unittest.TestCase):
    # why: the report-only workflow documents resolver setup and hand-back behavior.
    def test_resolver_setup_and_handback_contract(self):
        skill=Path(__file__).resolve().parents[2]
        reference=(skill/'references/naming.md').read_text()
        phases=(skill/'references/phases.md').read_text()
        self.assertIn('PATH',reference)
        self.assertIn('missing-resolver exit 2',phases)
        self.assertIn('does not block hand-back',phases)


    # why: moving the checker must preserve the reviewed skill word budget.
    def test_skill_does_not_exceed_reviewed_baseline(self):
        skill=Path(__file__).resolve().parents[2]/'SKILL.md'
        self.assertLessEqual(len(skill.read_text().split()),1790)

    def test_review_reference_records_adoption_deviation(self):
        # why: mstack owns the workflow deviation even though checkset owns the severity report.
        reference = (Path(__file__).resolve().parents[2] / 'references/naming.md').read_text()
        self.assertIn('deviation from draft-v4 §12', reference)
