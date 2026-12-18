"""Structure scoring belongs to the review workflow."""
from pathlib import Path
import unittest
SCRIPTS = Path(__file__).resolve().parents[1]


class StructureConcern(unittest.TestCase):
    def test_structure_is_a_scored_concern_with_legibility_bars(self):
        # why: SB 5: a scored "structure" concern, its bar per region and stage consistent with legibility's.
        # catches: a reviewer's SCORE[structure] refused as an unknown concern, or bars that drift from legibility.
        import sys
        sys.path.insert(0, str(SCRIPTS / "tests"))
        from test_review_ledger import rl
        self.assertIn("structure", rl.CONCERNS)
        for shape in rl.SHAPES:
            for stage in rl.STAGES:
                bars = rl.bars_for(shape, stage)
                self.assertEqual(bars["structure"], bars["legibility"], (shape, stage))
