# Rules: the method layer

A rule names a smell and, where safe, its fix. It finds sites; a primitive
makes any semantic edit (SKILL.md section 2). Never write a rule that
renames, moves or extracts: call the language server.

## ast-grep rules

Evidence: ast-grep 0.42.1 on vigil and a fixture (2026-12-05/06).

```yaml
# rules/len-eq-zero.yml
id: len-eq-zero
language: Rust
severity: warning
message: Compare emptiness with is_empty instead of a length against zero.
rule:
  pattern: $A.len() == 0
fix: $A.is_empty()
---
id: len-ne-zero
language: Rust
severity: warning
message: Compare emptiness with is_empty instead of a length against zero.
rule:
  pattern: $A.len() != 0
fix: '!$A.is_empty()'
```

```sh
ast-grep scan -r rules/len-eq-zero.yml src/     # prints findings and the diff
ast-grep scan -r rules/len-eq-zero.yml -U src/  # -U applies every fix
ast-grep scan -r rules/len-eq-zero.yml src/     # second run: nothing (idempotent)
```

- A rule file may hold several rules, separated by `---`; `-r` runs them all.
- `-U` (`--update-all`) applies fixes. Without it the run is a dry run that
  shows the diff.
- `severity: error` makes `scan` exit non-zero on a finding: use it for a
  CI gate. `warning` stays informational.
- The `fix` text applied cleanly and idempotently on ordinary code: two
  rewrites, `!items.is_empty()` with correct precedence. Review the diff as
  you would any proposal.
- Exclude test code (`--globs '!**/tests/**'`, or `ignores` in `sgconfig.yml`)
  when a rule is about production code: `fs-unwrap` found 409 hits, mostly in
  tests.
- Pipe `--json` into your own tooling; a rule that matches 409 sites is a
  survey, not a batch to apply.

## The macro limit

ast-grep treats a macro call as a **token tree**: it has no expression nodes
inside `assert_eq!(...)`, `vec![...]` or `format!(...)`. Measured on 0.42.1,
rule `assert_eq!($A.len(), 0)`:

| Site | Matches |
|---|---|
| `assert_eq!(f.len(), 0)` | yes: `$A` binds a single token |
| `assert_eq!(self.files.len(), 0)` | no |
| `assert_eq!(v.as_array().unwrap().len(), 0)` | no |

On vigil the surviving site was `assert_eq!(files.len(), 0)` and it **did**
match; the pilot's "matched nothing" observation was taken after an SSR edit
had already rewritten that line, leaving only the chained site, which cannot
match. Check the receiver shape, not the macro name. A receiver that is not a
single token (`self.files`, `v.as_array().unwrap()`) is invisible to the
pattern; write a literal token pattern if you must find it, or leave it to the
semantic layer: rust-analyzer SSR reaches inside macros, but is partial
on chained calls and adds parentheses (primitives.md). After either, run the
whole gate: the SSR rewrite of `assert_eq!(files.len(), 0)` kept the tests
green and still tripped `tq lint`.

Do not copy a structural rule into SSR (or back) and assume the same result.
A literal token pattern (`assert_eq!($$$ARGS, 0)`) finds every macro site; its
fix cannot know an expression's boundary and is not safe to apply.

## Codemod

Evidence: Codemod 1.18.7 (2026-12-06). Local JSSG works without a login and
without a registry; the CLI's default `run`, `search` and `publish` commands
are registry-shaped.

```sh
cd <target>      # cwd must be the target
npx codemod@1.18.7 jssg run <JS_FILE> --language ts --no-interactive --allow-dirty --dry-run
```

A JSSG file is ast-grep's JavaScript API: `root.root().findAll({rule: {pattern}})`,
`node.replace(...)`, `commitEdits`. A rename fixture rewrote 3 identifiers
(one in a template literal) in 4 ms. The tooling is TypeScript-shaped:
use it for TypeScript repositories, not as the engine for Rust, Python or
Dart.

## The OpenRewrite and Moderne lesson

OpenRewrite (rewrite-maven-plugin 6.46.1 with rewrite-static-analysis 2.41.1)
removed both unnecessary parentheses in a 22-line Java fixture and touched
nothing else. It also failed late: the plugin ran, resolved recipes, then
reported "Recipe(s) not found" because the recipe had moved to another
artifact; the first use pulled about 700 MB.

Borrow the model, not the engine:

- **A recipe is a discoverable, versioned object**, not a string in a build
  file: it has an id, a version, a description and a dry-run.
- **Check that a recipe exists before running it.** A failed run costs more
  than the lookup.
- Its recipes are Java and JVM; they are not the engine for Rust, Dart or
  Python.

For our rules: give each an `id` and a message that names the alternative, keep
them in a committed `rules/` directory, record the tool version beside them,
and make `scan` exit non-zero when a rule cannot load (a missing rule is a
red build, not a pass).
