"""Resolved declarations, one-based lines, zero-based columns, bounded subprocesses.

Dart uses analyzer elements; Python AST supplies spans and Pyright supplies every
reference identity. References are restricted to the explicit analyzed file set.
Absent resolver support is a RuntimeError, never a syntax-only fallback.
"""
import ast
import json
import os
from pathlib import Path
import shlex
import shutil
import subprocess
import tempfile
from urllib.parse import unquote, urlparse

from .lsp import Client


def analyze(root, files, language):
    root = Path(root).resolve()
    if language == 'dart':
        dart = os.environ.get('NAMING_DART') or shutil.which('dart')
        if not dart:
            raise RuntimeError('Dart resolver missing; set NAMING_DART to a Flutter SDK dart executable')
        package = Path(__file__).parent / 'dart'
        config = package / '.dart_tool/package_config.json'
        if not config.is_file():
            raise RuntimeError(f'Dart adapter dependencies missing; run dart pub get in {package}')
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json') as manifest:
            json.dump(files, manifest); manifest.flush()
            result = subprocess.run([dart, f'--packages={config}', str(package / 'bin/analyze.dart'),
                                     str(root), manifest.name], capture_output=True, text=True, timeout=600)
        if result.returncode:
            raise RuntimeError(result.stderr.strip())
        return json.loads(result.stdout)['declarations']
    if language != 'python':
        raise RuntimeError(f'Unsupported naming language: {language}')
    command = shlex.split(os.environ.get('NAMING_PYRIGHT', 'pyright-langserver'))
    if '--stdio' not in command:
        command.append('--stdio')
    client = Client(command, root)
    try:
        initialized = client.request('initialize', {'processId': os.getpid(), 'rootUri': root.as_uri(),
            'capabilities': {'workspace': {'configuration': True}},
            'workspaceFolders': [{'uri': root.as_uri(), 'name': root.name}]})
        if not initialized.get('capabilities', {}).get('referencesProvider'):
            raise RuntimeError('Python resolver does not advertise referencesProvider')
        client.notify('initialized', {})
        rows = []
        for path in files:
            source = (root / path).read_text()
            client.notify('textDocument/didOpen', {'textDocument': {'uri': (root / path).as_uri(),
                          'languageId': 'python', 'version': 1, 'text': source}})
            rows.extend(python_declarations(source, path))
        allowed = set(files)
        syntax = {path: ast.parse((root / path).read_text()) for path in files}
        for row in rows:
            locations = client.request('textDocument/references', {'textDocument': {
                'uri': (root / row['path']).as_uri()}, 'position': {
                'line': row['line'] - 1, 'character': row['column']},
                'context': {'includeDeclaration': False}})
            if locations is None:
                raise RuntimeError(f'Unresolved Python references: {row["path"]}:{row["line"]} {row["name"]}')
            for location in locations:
                target = Path(unquote(urlparse(location['uri']).path))
                try:
                    relative = target.relative_to(root).as_posix()
                except ValueError:
                    continue
                if relative not in allowed:
                    continue
                start = location['range']['start']
                owners = [other for other in rows if other['path'] == relative and
                          other['line'] <= start['line'] + 1 <= other['end_line'] and
                          other['kind'] in ('function', 'getter', 'setter', 'constructor', 'type')]
                owner = min(owners, key=lambda other: other['end_line'] - other['line'], default=None)
                row['references'].append({'path': relative, 'module': relative, 'line': start['line'] + 1,
                    'column': start['character'], 'scope': owner['qualified'] if owner else '', 'class_scope': owner['class_scope'] if owner else '', 'block': python_block(syntax[relative], start['line'] + 1)})
        return rows
    finally:
        client.close()


def python_declarations(source, path):
    tree = ast.parse(source, filename=path)
    lines = source.splitlines()
    rows = []
    exported = set()
    for node in tree.body:
        if isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id == '__all__' for t in node.targets):
            try:
                exported.update(ast.literal_eval(node.value))
            except (ValueError, TypeError):
                raise RuntimeError(f'Dynamic Python __all__ cannot be resolved: {path}')

    def visit(node, scopes, function):
        if isinstance(node, (ast.Lambda, ast.ListComp, ast.SetComp, ast.DictComp, ast.GeneratorExp)):
            scopes = [*scopes, f'<{type(node).__name__}@{node.lineno}:{node.col_offset}>']
            function = True
        kind = None
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            name = node.name
            kind = 'type' if isinstance(node, ast.ClassDef) else 'function'
            if kind == 'function':
                for decorator in node.decorator_list:
                    if isinstance(decorator, ast.Name) and decorator.id == 'property':
                        kind = 'getter'
                    elif isinstance(decorator, ast.Attribute) and decorator.attr in ('getter', 'setter'):
                        kind = decorator.attr
                if node.name in ('__init__', '__new__') and any(row['kind'] == 'type' and row['qualified'] == '.'.join(scopes) for row in rows):
                    kind = 'constructor'
            column = lines[node.lineno - 1].index(name, node.col_offset)
        elif isinstance(node, ast.arg):
            name, kind, column = node.arg, 'parameter', node.col_offset
        elif isinstance(node, ast.Name) and isinstance(node.ctx, ast.Store):
            name, kind, column = node.id, 'local' if function else 'field', node.col_offset
        elif isinstance(node, ast.Attribute) and isinstance(node.ctx, ast.Store) and isinstance(node.value, ast.Name) and node.value.id in ('self', 'cls'):
            classes = [row['qualified'] for row in rows if row['kind'] == 'type' and '.'.join(scopes).startswith(row['qualified'] + '.')]
            if classes:
                scopes = max(classes, key=len).split('.')
                function = False
                name, kind = node.attr, 'field'
                column = node.end_col_offset - len(name.encode())
        if kind:
            local = kind in ('local', 'parameter') or (kind in ('function', 'getter', 'setter', 'constructor', 'type') and function)
            visibility = 'local' if local else 'exported' if name in exported and not scopes else 'library' if name.startswith('_') else 'public'
            branches = (ast.If, ast.For, ast.AsyncFor, ast.While, ast.ExceptHandler, ast.IfExp)
            def complexity(current):
                if current is not node and isinstance(current, (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda)):
                    return 0
                increment = int(isinstance(current, branches))
                if isinstance(current, ast.BoolOp):
                    increment += len(current.values) - 1
                return increment + sum(complexity(child) for child in ast.iter_child_nodes(current))
            signature = lines[node.lineno - 1].encode()[:column].decode() + name if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) else lines[node.lineno - 1][:column + len(name)]
            column = len(lines[node.lineno - 1].encode()[:column].decode().encode('utf-16-le')) // 2 if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) else len(lines[node.lineno - 1][:column].encode('utf-16-le')) // 2
            class_owners = [row['qualified'] for row in rows if row['kind'] == 'type' and ('.'.join(scopes) == row['qualified'] or '.'.join(scopes).startswith(row['qualified'] + '.'))]
            row = dict(path=path, module=path, name=name, kind=kind, visibility=visibility, line=node.lineno,
                       column=column, end_line=node.end_lineno, end_column=len(lines[node.end_lineno - 1].encode()[:node.end_col_offset].decode().encode('utf-16-le')) // 2,
                       class_scope=max(class_owners, key=len, default=''), scope='.'.join(scopes), qualified='.'.join([*scopes, name]), references=[],
                       complexity=1 + complexity(node) if kind in ('function', 'getter', 'setter', 'constructor') else 0,
                       block=python_block(tree, node.lineno, parameter_scope=scopes if kind == 'parameter' else None),
                       signature=signature,
                       overridable=bool(kind in ('function', 'getter', 'setter', 'constructor') and class_owners and not any(isinstance(decorator, ast.Name) and decorator.id == 'staticmethod' for decorator in node.decorator_list) and not (name.startswith('__') and not name.endswith('__'))), resolver='pyright-references+python-ast')
            # Reassignments belong to the same lexical binding, not new declarations.
            if not any(r['qualified'] == row['qualified'] for r in rows):
                rows.append(row)
            if kind in ('type', 'function', 'getter', 'setter', 'constructor'):
                scopes = [*scopes, name]
                function = kind != 'type'
        for child in ast.iter_child_nodes(node):
            visit(child, scopes, function)
    visit(tree, [], False)
    return rows


def python_block(tree, line, parameter_scope=None):
    candidates = []
    for node in ast.walk(tree):
        for _, field in ast.iter_fields(node):
            if isinstance(field, list) and field and all(isinstance(item, ast.stmt) for item in field):
                if field[0].lineno <= line <= field[-1].end_lineno:
                    candidates.append((field[-1].end_lineno - field[0].lineno, field[0].lineno))
        if parameter_scope and isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name == parameter_scope[-1] and node.lineno <= line <= node.body[0].lineno:
            return node.body[0].lineno
    return min(candidates)[1] if candidates else 0
