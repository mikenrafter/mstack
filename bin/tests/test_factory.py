"""Check workflows/build-loop against the Open Factory Spec 0.2.0 and against the build-loop skill.

The Factory is a trial (owner Q-20, 2026-12-19): the skill stays the source of truth, so these tests
also fail when a stage points at a skill section that no longer exists, or when a build-loop phase
or owner gate has no stage.
"""
import copy
import hashlib
import json
from pathlib import Path
import unittest

import jsonschema
from referencing import Registry, Resource
import yaml

ROOT = Path(__file__).resolve().parents[2]
FACTORY = ROOT / "workflows" / "build-loop"
SCHEMAS = ROOT / "workflows" / "ofs-schemas" / "0.2.0"

# Every build-loop phase (SKILL.md §1-§12, front.md §1b, review-v2.md schedule) as a stage.
PHASES = {"scope", "grill", "press-release", "mockup", "spec", "red", "spec-gate", "green",
          "white-box", "review", "fix", "review-fable", "step-back", "tier-2", "pilot-approval",
          "bots", "ship", "handoff"}
# Owner gates: stage/gate -> blocking. Only the scope question carries a default.
GATES = {"scope/scope": False, "press-release/press-release": True, "mockup/sign-off": True,
         "step-back/stop-stuck": True, "pilot-approval/owner-ok": True,
         "ship/one-way-door": True, "ship/push": True}


def schema_registry():
    resources = []
    for path in SCHEMAS.glob("*.schema.json"):
        resource = Resource.from_contents(json.loads(path.read_text()))
        resources.append((path.name, resource))
    return Registry().with_resources(resources)


def validator(name):
    schema = json.loads((SCHEMAS / name).read_text())
    return jsonschema.Draft202012Validator(schema, registry=schema_registry())


def frontmatter(path):
    _, head, _ = path.read_text().split("---\n", 2)
    return yaml.safe_load(head)


def load_factory():
    return yaml.safe_load((FACTORY / "factory.yaml").read_text())


def load_workers():
    return {p.parent.name: frontmatter(p) for p in sorted(FACTORY.glob("workers/*/worker.md"))}


def scopes(scope):
    """Yield each scope (root first) as (worker, start, stages)."""
    yield scope["worker"], scope["start"], scope["stages"]
    for stage in scope["stages"].values():
        if "stages" in stage:
            yield from scopes(stage)


def targets(edges):
    return [edges] if isinstance(edges, str) else [edge["stage"] for edge in edges]


def structure_errors(factory, workers):
    """The spec's cross-file rules (SPEC.md §5.2-§5.3) that its JSON Schemas cannot express."""
    errors = []
    foremen = [name for name, w in workers.items() if w.get("workerRole") == "foreman"]
    if len(foremen) != 1:
        errors.append(f"expected one foreman, found {foremen}")
    blueprint = factory["blueprint"]
    if foremen and blueprint["worker"] != foremen[0]:
        errors.append(f"root scope worker {blueprint['worker']} is not the foreman")
    errors += [f"{name} declares spawnableBy" for name, w in workers.items() if "spawnableBy" in w]
    seen = set()
    for scope_worker, start, stages in scopes(blueprint):
        for name, stage in stages.items():
            if name in seen:
                errors.append(f"stage name {name} is used twice")
            seen.add(name)
            if stage["worker"] not in workers:
                errors.append(f"{name}: unknown worker {stage['worker']}")
            if "stages" in stage and stage["worker"] in foremen:
                errors.append(f"{name}: the foreman staffs a nested scope")
            prompt = stage.get("prompt")
            if isinstance(prompt, dict) and not (FACTORY / prompt["file"]).is_file():
                errors.append(f"{name}: prompt file {prompt['file']} is missing")
            for target in targets(stage["to"]):
                if target != "end" and target not in stages:
                    errors.append(f"{name}: edge to {target} leaves its scope")
        if "end" in targets(start["to"]):
            errors.append("start.to targets end")
        reached, todo = set(), list(targets(start["to"]))
        while todo:
            name = todo.pop()
            if name in reached or name == "end" or name not in stages:
                continue
            reached.add(name)
            todo += targets(stages[name]["to"])
        if not any("end" in targets(stages[n]["to"]) for n in reached):
            errors.append(f"end is not reachable in the scope driven by {scope_worker}")
    return errors


class SchemaCopies(unittest.TestCase):
    def test_vendored_schemas_match_the_recorded_upstream_hashes(self):
        # catches: a local edit to a vendored schema that loosens what the Factory is checked against
        for line in (SCHEMAS / "SHA256SUMS").read_text().splitlines():
            digest, name = line.split()
            with self.subTest(name=name):
                self.assertEqual(hashlib.sha256((SCHEMAS / name).read_bytes()).hexdigest(), digest)


class Factory(unittest.TestCase):
    def setUp(self):
        self.factory = load_factory()
        self.workers = load_workers()

    def test_factory_yaml_validates_against_the_spec_schema(self):
        # catches: a gate written as a list, a stage with both prompt and stages, a missing schemaVersion
        errors = [e.message for e in validator("factory.schema.json").iter_errors(self.factory)]
        self.assertEqual(errors, [])

    def test_each_worker_frontmatter_validates_against_the_spec_schema(self):
        # catches: a worker setting both model and harness, or a workerRole the spec does not define
        check = validator("worker.schema.json")
        for name, worker in self.workers.items():
            with self.subTest(worker=name):
                self.assertEqual([e.message for e in check.iter_errors(worker)], [])

    def test_cross_file_rules_hold(self):
        # catches: a stage staffed by a worker with no worker.md, a dangling edge, end cut off
        self.assertEqual(structure_errors(self.factory, self.workers), [])

    def test_cross_file_rules_reject_a_broken_graph(self):
        # catches: structure_errors returning [] for everything, which would make the test above vacuous
        factory, workers = copy.deepcopy(self.factory), copy.deepcopy(self.workers)
        workers["tester"]["workerRole"] = "foreman"
        factory["blueprint"]["stages"]["handoff"]["to"] = "ship"
        factory["blueprint"]["stages"]["red"]["worker"] = "nobody"
        errors = structure_errors(factory, workers)
        self.assertTrue(any("one foreman" in e for e in errors), errors)
        self.assertTrue(any("end is not reachable" in e for e in errors), errors)
        self.assertTrue(any("unknown worker nobody" in e for e in errors), errors)


class Coverage(unittest.TestCase):
    def setUp(self):
        self.stages = {name: stage for _, _, stages in scopes(load_factory()["blueprint"])
                       for name, stage in stages.items()}

    def test_every_build_loop_phase_has_a_stage(self):
        # catches: a phase added to build-loop (or dropped here) without the Factory following
        self.assertEqual(set(self.stages), PHASES)

    def test_every_owner_gate_is_present_and_marked_blocking_or_defaulted(self):
        # catches: a blocking owner gate (mock-up sign-off, one-way door) quietly turned into a default
        found = {}
        for name, stage in self.stages.items():
            for gate, body in stage.get("gates", {}).items():
                mark = body.get("x-mstack", {})
                found[f"{name}/{gate}"] = mark.get("blocking")
                if mark.get("blocking") is False:
                    self.assertTrue(mark.get("default"), f"{name}/{gate} has no default")
        self.assertEqual(found, GATES)

    def test_every_stage_source_names_a_heading_that_exists(self):
        # catches: a build-loop section renamed or removed while a stage still points at it
        for name, stage in self.stages.items():
            source = stage["x-mstack"]["source"]
            lines = {line.lstrip("#").strip()
                     for line in (ROOT / source["file"]).read_text().splitlines() if line.startswith("#")}
            with self.subTest(stage=name):
                self.assertIn(source["heading"], lines)


if __name__ == "__main__":
    unittest.main()
