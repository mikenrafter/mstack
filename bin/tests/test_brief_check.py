import copy
import importlib.machinery
import importlib.util
import json
from pathlib import Path
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / "brief-check"
loader = importlib.machinery.SourceFileLoader("brief_check", str(SCRIPT))
spec = importlib.util.spec_from_loader(loader.name, loader)
mod = importlib.util.module_from_spec(spec)
loader.exec_module(mod)

class BriefCheck(unittest.TestCase):
    def setUp(self):
        self.header = mod.json_block(mod.REFERENCE.read_text())
        self.header["round_focus"] = {
            "most_important": ["Revocation prevents reads"],
            "invariants": ["Cache honors revocation"],
            "priority_concerns": ["security"], "lower_priority": [],
            "evidence": ["Revocation test pending"],
        }

    def brief(self, header):
        return "## Dispatch\n```json\n" + json.dumps(header) + "\n```\n## Task\nImplement."

    def test_complete_header(self):
        self.assertEqual(mod.check(self.brief(self.header)), [])

    def test_each_clause_omission_is_named(self):
        for field in self.header:
            with self.subTest(field=field):
                header = copy.deepcopy(self.header)
                del header[field]
                self.assertTrue(any(field in error for error in mod.check(self.brief(header))))

    def test_clauses_in_task_cannot_fill_header(self):
        text = "## Dispatch\n```json\n{}\n```\n## Task\n" + self.brief(self.header)
        self.assertTrue(mod.check(text))

    def test_placeholders_and_empty_evidence_fail(self):
        self.assertTrue(mod.check(self.brief(mod.json_block(mod.REFERENCE.read_text()))))
        self.header["round_focus"]["evidence"] = []
        self.assertIn("round_focus.evidence must not be empty", mod.check(self.brief(self.header)))

    def test_header_must_precede_task_and_be_unique(self):
        self.assertTrue(mod.check("## Task\n" + self.brief(self.header)))
        self.assertTrue(mod.check(self.brief(self.header) + "\n" + self.brief(self.header)))

    def test_malformed_header(self):
        for block in ("[]", "{broken", "null"):
            self.assertTrue(mod.check("## Dispatch\n```json\n" + block + "\n```"))
        self.assertTrue(mod.check("## Task\nNo header"))

if __name__ == "__main__":
    unittest.main()
