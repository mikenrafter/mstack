"""Resolved-adapter contracts and committed-diff admission."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPTS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SCRIPTS))
from naming_check.adapters import analyze


class AdapterContracts(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)

    def write(self, name, source):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(source)

    # why: same-spelled parameters must not acquire one another's resolved uses.
    # catches: name-text matching in place of reference resolution.
    def test_python_references_preserve_shadowed_identity(self):
        self.write('a.py', 'def load_records(value):\n    if value:\n        return value\n    return None\n\ndef other(value):\n    return value\n')
        rows = analyze(self.root, ['a.py'], 'python')
        parameters = [row for row in rows if row['name'] == 'value']
        self.assertEqual(len(parameters), 2)
        self.assertEqual([len(row['references']) for row in parameters], [2, 1])
        self.assertEqual([row['visibility'] for row in parameters], ['local', 'local'])
        self.assertEqual(next(row for row in rows if row['name'] == 'load_records')['complexity'], 2)

    # why: real-name fixtures require resolved fields, locals and constituent names.
    # catches: documentSymbol-only inventories silently omitting locals/parameters.
    def test_dart_declarations_and_references_include_locals(self):
        self.write('pubspec.yaml', 'name: naming_fixture\nenvironment:\n  sdk: ">=3.9.0 <4.0.0"\n')
        self.write('lib/a.dart', 'class TodayData {\n  int sampleCount = 0;\n  int readCount(int increment) {\n    final nextCount = sampleCount + increment;\n    return nextCount;\n  }\n}\nclass CoachData {}\nclass StressData {}\nclass UpdateInfo {}\nclass BannerInfo {}\n')
        rows = analyze(self.root, ['lib/a.dart'], 'dart')
        names = {row['name']: row for row in rows}
        self.assertTrue({'TodayData', 'CoachData', 'StressData', 'UpdateInfo', 'BannerInfo'} <= names.keys())
        self.assertEqual(names['nextCount']['visibility'], 'local')
        self.assertEqual(len(names['nextCount']['references']), 1)
        self.assertEqual(names['increment']['visibility'], 'local')
        self.assertEqual(names['TodayData']['visibility'], 'public')

    # why: a missing server is tool failure even with syntactically valid input.
    # catches: falling back to unresolved AST reference matching.
    def test_missing_python_resolver_refuses_analysis(self):
        self.write('a.py', 'value = 1\n')
        prior = os.environ.get('NAMING_PYRIGHT')
        os.environ['NAMING_PYRIGHT'] = '/nonexistent/naming-server'
        try:
            with self.assertRaises(RuntimeError):
                analyze(self.root, ['a.py'], 'python')
        finally:
            if prior is None:
                del os.environ['NAMING_PYRIGHT']
            else:
                os.environ['NAMING_PYRIGHT'] = prior

    # why: body changes cannot force legacy renames; declaration renames are admitted.
    # catches: treating all touched method spans as admitted naming declarations.
    def test_cli_body_only_and_renamed_declaration_ratchet(self):
        def git(*args):
            subprocess.run(['git', '-C', str(self.root), *args], check=True, capture_output=True)
        git('init', '-q', '-b', 'main')
        self.write('a.py', 'def load_data():\n    return 1\n')
        git('add', 'a.py'); git('commit', '-qm', 'fixture base'); git('tag', 'base')
        self.write('a.py', 'def load_data():\n    return 2\n')
        git('add', 'a.py'); git('commit', '-qm', 'body only')
        command = [sys.executable, '-I', str(SCRIPTS / 'naming-check'), '--repo', str(self.root), '--base', 'base', '--json']
        result = subprocess.run(command, capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout)['findings'], [])
        self.write('a.py', 'def load_info():\n    return 2\n')
        git('add', 'a.py'); git('commit', '-qm', 'rename declaration')
        result = subprocess.run(command, capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        found = json.loads(result.stdout)['findings']
        self.assertTrue(any(row['rule'] == 'R9' and row['name'] == 'load_info' for row in found))
        self.assertEqual({row['severity'] for row in found}, {'suggest'})
