# Resolved naming adapters

The CLI checks committed declarations against the merge base. `--working-tree`
explicitly includes staged, unstaged and untracked source files. A pure file
rename retains declaration identities; moving a pilot into structural scope
admits its declarations. Naming findings currently always exit 0. Exit 1 is
reserved for approved enforcement; no rule can activate it in this chunk.
Invocation, syntax, resolver and Git failures exit 2, with incomplete coverage.

Run `dart pub get` in `dart/` before first use. Set `NAMING_DART` to the Flutter
SDK's Dart executable for Flutter projects. Set `NAMING_PYRIGHT` to an explicit
`pyright-langserver` command (with optional arguments). Missing executables are
errors. The Dart adapter pins analyzer through its own pubspec and lockfile;
it never imports skill helpers. Python uses only the standard library plus
the configured Pyright server. Live adapter tests require these environment
variables; the tool itself never skips missing resolvers.

Examples:

```sh
naming-check --repo /path/to/project --base main --json
naming-check --repo /path/to/edge --base HEAD --inventory --include 'lib/*' --json
naming-check --repo /path/to/mstack --base HEAD --inventory --include 'skills/*/scripts/*' --json
```

Repeated `--include` and `--exclude` accept shell-style path globs. Defaults
exclude `lib/pilot/*`, generated `.g.dart` and `.freezed.dart` from measurement.
Their committed sources remain available for resolving imports. Supported
languages are Dart and Python; `--language` rejects unsupported values. Other
tracked file types are outside the automatic inventory, not analyzed as code.
Each inventory reports file counts per supported language. Tests are inventoried
for reference resolution but receive no structural naming suggestions; their
label rules are not yet measured.

Both adapters emit declaration kind, lexical owner, span, visibility, resolved
references within the explicitly analyzed set, and function complexity. Lines
are one-based; columns are zero-based UTF-16 offsets. Public/overridable distant
reach is applied by the rule layer. A declaration with no references has D=0.
Dart complexity counts AST branches, conditional expressions, catches and
short-circuit operators, excluding nested functions. Python counts analogous
AST branches and short-circuit alternatives, excluding nested functions/lambdas.
These are explicit syntactic approximations, not path feasibility analyses.

The current CLI measures exposure and admission concepts and suggests R2 length,
R8 concept collisions and R9 vague constituent tokens. Missing lexicon/acronym
context makes these provisional review prompts. History, roles/order, suffix
baselines, test-label semantics and rollout/exceptions are explicitly unmeasured.
Source revisions in JSON describe the Git snapshot. Dart dependency resolution
uses the selected project's existing package configuration, rebasing its own
package to the snapshot and retaining external package locations.

For ignored generated imports, pass an explicit `--generated` relative glob.
These files are read into the temporary resolver snapshot, excluded from naming
measurements, and recorded with SHA-256 hashes in JSON. No source files are generated
or modified. Missing imports without this explicit input remain resolver failures.

Global and nonlocal Python value assignments retain their original binding owner.
Accessor bodies and anonymous functions have separate lexical scopes. Enclosing
complexity comes from the actual function syntax, including closures and
comprehensions. Python capture patterns, PEP 695 declarations, comprehension
assignment expressions, and global/nonlocal redeclarations of functions or
classes currently return exit 2 with a binding-coverage explanation.

Dart references use resolved type tokens, identifiers, argument labels, operators,
pattern fields and constructor forwarding. Generic members resolve to their base
declaration. Extension-type representation fields and primary constructors are
included. Constructor field parameters carry alias provenance so a later history
index can avoid treating copied names as independent vocabulary votes.
