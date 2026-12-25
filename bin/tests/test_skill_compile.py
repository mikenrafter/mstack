import copy
import importlib.machinery
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

SCRIPT = Path(__file__).resolve().parents[1] / "skill-compile"
loader = importlib.machinery.SourceFileLoader("skill_compile", str(SCRIPT))
spec = importlib.util.spec_from_loader(loader.name, loader)
mod = importlib.util.module_from_spec(spec)
loader.exec_module(mod)

class SkillCompile(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.source, self.compiled, self.manifest = mod.paths(self.root)
        self.source.parent.mkdir(parents=True)
        self.compiled.parent.mkdir(parents=True)
        self.front = "---\nname: build-loop\ndescription: Fixture\n---\n"
        self.source.write_text(self.front + "Instructions for fixture with more source words than compiled.\n")
        self.compiled.write_text(self.front + "Instructions.\n")
        self.evidence = {**mod.fingerprints(self.root), "assessor": "independent", "assessor_run_id": "judge", "runs": []}
        for kind in ("source", "compiled"):
            for context in ("short", "long"):
                self.evidence["runs"].append({
                    "run_id": kind + context, "copy": kind, "context": context,
                    "model": "fixture-model", "effort": "high",
                    "padding_tokens": 0 if context == "short" else 8192,
                    "padding_sha256": mod.digest(context.encode()),
                    "loaded_tokens": 30 if kind == "source" else 10,
                    "answers": {q: {"answer": "Fixture answer", "pass": True, "reason": "Fixture assessment"} for q in mod.QUESTIONS},
                })

    def test_approval_roundtrip_omits_private_answers(self):
        evidence_path = self.root / "evidence.json"
        evidence_path.write_text(json.dumps(self.evidence))
        mod.approve(self.root, evidence_path)
        mod.check(self.root)
        text = self.manifest.read_text()
        self.assertNotIn("Fixture answer", text)
        self.assertNotIn("Fixture assessment", text)

    def test_gate_rejects_missing_answer_failed_verdict_and_stale_source(self):
        for mutation in ("missing", "failed", "stale", "same-id", "padding", "tokens", "effort"):
            with self.subTest(mutation=mutation):
                evidence = copy.deepcopy(self.evidence)
                run = evidence["runs"][0]
                if mutation == "missing":
                    del run["answers"]["Q01"]
                elif mutation == "failed":
                    run["answers"]["Q01"]["pass"] = False
                elif mutation == "stale":
                    evidence["source_sha256"] = "0" * 64
                elif mutation == "same-id":
                    run["run_id"] = "judge"
                elif mutation == "padding":
                    evidence["runs"][1]["padding_tokens"] = 1
                elif mutation == "tokens":
                    evidence["runs"][2]["loaded_tokens"] = 40
                else:
                    run["effort"] = "low"
                with self.assertRaises(ValueError):
                    mod.validate_evidence(self.root, evidence)

    def test_reference_edit_invalidates_readback(self):
        (self.source.parent / "references").mkdir()
        (self.source.parent / "references/rules.md").write_text("Changed rule")
        with self.assertRaisesRegex(ValueError, "source_tree_sha256"):
            mod.validate_evidence(self.root, self.evidence)

    def test_both_copies_have_caps(self):
        for path in (self.source, self.compiled):
            original = path.read_text()
            path.write_text(self.front + "word " * 1701)
            with self.assertRaisesRegex(ValueError, "exceeds"):
                mod.validate_copies(self.root)
            path.write_text(original)

    def test_candidate_uses_babeltele_and_invalidates_manifest(self):
        self.manifest.write_text("old approval")
        with patch.object(mod.subprocess, "run") as run:
            run.return_value.stdout = "Compressed rules."
            mod.candidate(self.root)
        self.assertEqual(run.call_args.args[0], ["babeltele", "compress"])
        self.assertFalse(self.manifest.exists())
        self.assertTrue(self.compiled.read_text().startswith(self.front))

    def test_compiler_failure_keeps_existing_approval_and_artifact(self):
        self.manifest.write_text("existing approval")
        original = self.compiled.read_bytes()
        with patch.object(mod.subprocess, "run", side_effect=mod.subprocess.CalledProcessError(1, "babeltele")):
            with self.assertRaises(mod.subprocess.CalledProcessError):
                mod.candidate(self.root)
        self.assertEqual(self.compiled.read_bytes(), original)
        self.assertEqual(self.manifest.read_text(), "existing approval")

if __name__ == "__main__":
    unittest.main()
