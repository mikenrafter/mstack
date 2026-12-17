"""Committed Git inventories and advisory diagnostics; no rollout state is mutated."""
import argparse
from collections import Counter, defaultdict
import fnmatch
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile

from .adapters import analyze
from .rules import ConceptVocabulary, concepts, exposure, tokens

VAGUE = set('data info item thing stuff temp obj value result handle process manager helper util misc'.split())
TYPE_KINDS = {'type'}


def git(root, *args):
    result = subprocess.run(['git', '-C', str(root), *args], capture_output=True)
    if result.returncode:
        raise RuntimeError(result.stderr.decode(errors='replace').strip())
    return result.stdout


def source_language(path, content):
    if path.endswith('.dart'):
        return 'dart'
    if path.endswith('.py') or (not Path(path).suffix and content.startswith(b'#!') and b'python' in content.split(b'\n', 1)[0]):
        return 'python'
    return None


def inventory(root, revision, includes, excludes, generated=()):
    """Materialize tracked sources at the actual revision, excluding ignored edits."""
    paths = (git(root, 'ls-tree', '-rz', '--name-only', revision) if revision else git(root, 'ls-files', '-z', '--cached', '--others', '--exclude-standard')).decode().split('\0')
    def content_at(path):
        return git(root, 'show', f'{revision}:{path}') if revision else (root / path).read_bytes()
    grouped = defaultdict(list)
    with tempfile.TemporaryDirectory(prefix='naming-snapshot-') as temporary:
        snapshot = Path(temporary)
        for path in sorted(set(paths)):
            if not revision and not (root / path).is_file():
                continue
            if not path:
                continue
            # Keep package manifests/imports available even when rules target a subdirectory.
            if path.endswith(('pubspec.yaml', 'analysis_options.yaml', 'pyrightconfig.json')):
                target = snapshot / path; target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(content_at(path))
            if not (path.endswith(('.dart', '.py')) or not Path(path).suffix):
                continue
            content = content_at(path)
            language = source_language(path, content)
            if language:
                target = snapshot / path; target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(content)
                if any(fnmatch.fnmatch(path, pattern) for pattern in includes) and not any(fnmatch.fnmatch(path, pattern) for pattern in excludes):
                    grouped[language].append(path)
        generated_inputs = []
        for pattern in generated:
            for source in sorted(root.glob(pattern)):
                if not source.is_file():
                    continue
                relative = source.relative_to(root)
                target = snapshot / relative
                if target.exists() and revision:
                    raise RuntimeError(f'Generated input overlaps a committed file: {relative}')
                for selected in grouped.values():
                    if relative.as_posix() in selected:
                        selected.remove(relative.as_posix())
                content = source.read_bytes()
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(content)
                generated_inputs.append(dict(path=relative.as_posix(), sha256=hashlib.sha256(content).hexdigest()))
        configuration_paths = {root / '.dart_tool/package_config.json'}
        configuration_paths.update(root / Path(path).parent / '.dart_tool/package_config.json'
                                   for path in paths if path.endswith('pubspec.yaml'))
        for package_config in sorted(configuration_paths):
            if not grouped['dart'] or not package_config.exists():
                continue
            from urllib.parse import urljoin, unquote, urlparse
            original = json.loads(package_config.read_text())
            for package in original['packages']:
                resolved = urljoin(package_config.as_uri(), package['rootUri'])
                if urlparse(resolved).scheme != 'file':
                    raise RuntimeError(f'Unsupported Dart package URI: {resolved}')
                original_path = Path(unquote(urlparse(resolved).path))
                try:
                    package['rootUri'] = (snapshot / original_path.relative_to(root)).as_uri()
                except ValueError:
                    package['rootUri'] = resolved
            destination = snapshot / package_config.relative_to(root)
            destination.parent.mkdir(parents=True, exist_ok=True)
            destination.write_text(json.dumps(original))
        rows = []
        for language, files in sorted(grouped.items()):
            if files:
                rows.extend(analyze(snapshot, sorted(files), language))
        occurrences = Counter()
        for row in rows:
            key = (row['path'], row['qualified'])
            occurrences[key] += 1
            if occurrences[key] > 1:
                row['qualified'] += '#' + str(occurrences[key])
        return rows, {language: len(files) for language, files in grouped.items() if files}, generated_inputs


def measure(row):
    references = row['references']
    reach = 0
    for reference in references:
        if reference.get('module', reference['path']) != row.get('module', row['path']):
            reach = max(reach, 4)
        elif reference['scope'] != row['scope'] and reference['scope'] != row['qualified']:
            reach = max(reach, 3 if reference.get('class_scope', '') != row.get('class_scope', '') else 2)
        else:
            reach = max(reach, int(reference.get('block') != row.get('block')))
    by_file = defaultdict(list)
    for reference in references:
        by_file[reference['path']].append(reference['line'])
    span = max((max(lines) - min(lines) for lines in by_file.values()), default=0)
    distance = 0 if span <= 10 else 1 if span <= 40 else 2
    return reach, distance


def diagnostics(rows, admitted):
    vocabulary = ConceptVocabulary({row['name']: row['name'] for row in rows if row['kind'] in TYPE_KINDS})
    owners = {}
    for row in rows:
        if row['kind'] in ('function', 'getter', 'setter', 'constructor'):
            owners.setdefault((row['path'], row['qualified']), row)
    found = []
    collisions = defaultdict(list)
    for row in rows:
        literal, admission = concepts(row['name'], vocabulary, self_name=row['name'] if row['kind'] in TYPE_KINDS else None)
        row['concepts'] = dict(literal=literal, admission=admission)
        reach, distance = measure(row)
        owner = owners.get((row['path'], row['scope']))
        complexity = row.get('enclosing_complexity', owner['complexity'] if owner else 0) if row['kind'] in ('local', 'parameter') else 0
        complexity_score = 0 if complexity <= 5 else 1 if complexity <= 15 else 2
        row['exposure'] = exposure(row['visibility'], reach, distance, complexity_score,
                                   overridable=row['overridable'])
        identity = row['path'] + '::' + row['qualified']
        row['identity'] = identity
        canonical = tuple(sorted(word for word in admission if word not in ('for', 'of', 'to')))
        collisions[canonical].append(row)
        if identity not in admitted or any(part in ('test', 'tests') for part in Path(row['path']).parts) or row['name'].startswith('test_'):
            continue
        def emit(rule, message, action):
            found.append({**row, 'rule': rule, 'nm_source': {'R2': 'NM 4', 'R9': 'NM 6'}[rule], 'severity': 'suggest', 'deterministic': True,
                          'message': message, 'action': action})
        vague = sorted(set(tokens(row['name'])) & VAGUE)
        if vague:
            emit('R9', 'vague constituent tokens: ' + ', '.join(vague), 'review domain meaning; do not pad the name')
        if len(admission) > 5:
            emit('R2', f'{len(admission)} admission concepts exceeds target five', 'review the declaration responsibility')
        if row['exposure']['tier'] != 'T0' and len(row['name'].lstrip('_')) < 3:
            emit('R2', 'short spelling needs acronym or contextual evidence', 'review contextual exemption')
    for key, peers in collisions.items():
        if len(peers) < 2:
            continue
        # Identical spellings in separate lexical scopes are not permutation drift.
        if len({peer['name'] for peer in peers}) < 2:
            continue
        for row in peers:
            if row['identity'] in admitted and not any(part in ('test', 'tests') for part in Path(row['path']).parts) and not row['name'].startswith('test_'):
                found.append({**row, 'rule': 'R8', 'nm_source': 'NM 4', 'severity': 'suggest', 'deterministic': True,
                    'message': 'canonical concept multiset also used by ' + ', '.join(sorted({p['name'] for p in peers if p['name'] != row['name']})),
                    'action': 'review whether the names express different meanings'})
    return sorted(found, key=lambda row: (row['path'], row['line'], row['rule'], row['identity']))


def admitted_declarations(root, base, head, rows, prior, working_tree):
    """Admit actual added name locations, including new shadowed bindings.

    A path newly entering structural scope admits all its declarations. Within
    existing paths, unchanged occurrence counts retain legacy names even when
    their initializer/body changes. Ambiguous matching is a coverage failure.
    """
    import re
    def key(row):
        qualified = re.sub(r'<(Lambda|ListComp|SetComp|DictComp|GeneratorExp)@\d+:\d+>', r'<\1>', row['qualified'])
        qualified = re.sub(r'<callback@\d+>', '<callback>', qualified)
        return row['path'], re.sub(r'#\d+$', '', qualified)
    old_counts = Counter(key(row) for row in prior)
    current = defaultdict(list)
    for row in rows:
        current[key(row)].append(row)
    old_paths = {row['path'] for row in prior}
    added = {}
    admitted = set()
    for binding, declarations in current.items():
        path, _ = binding
        if path not in old_paths:
            admitted.update(row['path'] + '::' + row['qualified'] for row in declarations)
            continue
        delta = len(declarations) - old_counts[binding]
        if delta <= 0:
            continue
        if path not in added:
            arguments = ['diff', '--unified=0', '--no-ext-diff', '--no-textconv', '--no-color', base]
            if not working_tree:
                arguments.append(head)
            patch = git(root, *arguments, '--', path).decode()
            lines = set()
            for match in re.finditer(r'^@@ -\d+(?:,\d+)? \+(\d+)(?:,(\d+))? @@', patch, re.MULTILINE):
                start = int(match[1]); count = int(match[2]) if match[2] is not None else 1
                lines.update(range(start, start + count))
            added[path] = lines
        candidates = [row for row in declarations if row['line'] in added[path]]
        if old_counts[binding] and len(candidates) > delta:
            raise RuntimeError(f'Ambiguous added declaration identity: {path}::{binding[1]}; split the changes for an exact admission diff')
        admitted.update(row['path'] + '::' + row['qualified'] for row in candidates)
    return admitted


def main(argv=None):
    parser = argparse.ArgumentParser(description='Suggest naming improvements for added/renamed declarations')
    parser.add_argument('--repo', type=Path, default=Path('.'))
    parser.add_argument('--base', default='origin/main')
    parser.add_argument('--inventory', action='store_true')
    parser.add_argument('--working-tree', action='store_true')
    parser.add_argument('--json', action='store_true')
    parser.add_argument('--include', action='append', default=[])
    parser.add_argument('--exclude', action='append', default=[])
    parser.add_argument('--generated', action='append', default=[], help='ignored generated sources used only for resolution (relative glob)')
    parser.add_argument('--language', choices=['dart', 'python'])
    args = parser.parse_args(argv)
    root = args.repo.resolve()
    try:
        head = git(root, 'rev-parse', 'HEAD').decode().strip()
        base = git(root, 'merge-base', args.base, head).decode().strip()
        includes = args.include or ['*']
        excludes = args.exclude + ['*.g.dart', '*.freezed.dart', 'lib/pilot/*']
        rows, coverage, generated_inputs = inventory(root, None if args.working_tree else head, includes, excludes, args.generated)
        if args.language and set(coverage) - {args.language}:
            raise RuntimeError(f'Analyzed files conflict with configured language {args.language}')
        if args.inventory:
            admitted = {row['path'] + '::' + row['qualified'] for row in rows}
        else:
            prior, _, _ = inventory(root, base, includes, excludes, args.generated)
            # Pure file renames preserve declaration identity; pilot admissions remain new.
            changes = git(root, 'diff', '--name-status', '-z', '-M', base, head).decode().split('\0')
            index = 0
            while index < len(changes) and changes[index]:
                status = changes[index]; index += 1
                if status.startswith('R'):
                    old, new = changes[index:index + 2]; index += 2
                    for previous in prior:
                        if previous['path'] == old:
                            previous['path'] = new
                else:
                    index += 1
            admitted = admitted_declarations(root, base, head, rows, prior, args.working_tree)
        found = diagnostics(rows, admitted)
        report = dict(version=1, revisions=dict(base=base, head=head, working_tree=args.working_tree), coverage=coverage,
                      declarations=len(rows), admitted=len(admitted), findings=found, generated_resolution_inputs=generated_inputs,
                      measurements={'rules': dict(Counter(row['rule'] for row in found)),
                        'visibility': dict(Counter(row['visibility'] for row in rows)),
                        'exposure': dict(Counter(row['exposure']['score'] for row in rows)),
                        'components': {component: dict(Counter(row['exposure'][component] for row in rows)) for component in ('V', 'R', 'D', 'C')},
                        'kinds': dict(Counter(row['kind'] for row in rows))},
                      not_yet_measured=['history', 'lexicon', 'roles/order', 'suffix baselines',
                                        'test-label semantics', 'exceptions/rollout'], stage='suggest')
        if args.json:
            print(json.dumps(report, sort_keys=True))
        else:
            for row in found:
                print(f'{row["path"]}:{row["line"]}: readability: {row["rule"]} {row["name"]} {row["message"]}; {row["action"]}')
        return 0
    except Exception as error:
        if args.json:
            print(json.dumps({'version': 1, 'error': str(error), 'coverage': 'incomplete', 'findings': []}))
        print(f'naming-check: {error}', file=sys.stderr)
        return 2
