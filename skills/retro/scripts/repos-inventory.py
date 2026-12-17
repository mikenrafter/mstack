#!/usr/bin/env python3
"""Read-only inventory of ~/Documents/repos: misplaced or broken worktrees first, then other entries.

T3 Code manages its own worktrees under ~/.t3/worktrees; they are not misplaced."""
import os, subprocess, json, pathlib, collections
R = pathlib.Path.home() / "Documents/repos"
T3 = str(pathlib.Path.home() / ".t3/worktrees") + "/"
def git(path, *a):
    r = subprocess.run(["git", "-C", str(path), *a], capture_output=True, text=True, timeout=60)
    return r.stdout.strip() if r.returncode == 0 else None
rows = []
mains = {}
for e in sorted(R.iterdir()):
    if not e.is_dir():
        rows.append(("file", e.name, "")); continue
    g = e / ".git"
    if e.name.endswith((".research", ".worktrees")):
        base = e.name.rsplit(".", 1)[0]
        rows.append(("sidecar" if (R / base).exists() else "orphan-sidecar", e.name, "" if (R / base).exists() else f"no {base}/")); continue
    if g.is_dir():
        mains[e.name] = e; rows.append(("main", e.name, "")); continue
    if g.is_file():
        common = git(e, "rev-parse", "--path-format=absolute", "--git-common-dir")
        owner = pathlib.Path(common).parent if common else None
        rows.append(("misplaced-worktree" if owner else "broken-worktree", e.name, str(owner) if owner else g.read_text().strip())); continue
    rows.append(("not-git", e.name, ""))
# worktrees of every main checkout that live outside <project>.worktrees/
wt = []
for name, path in mains.items():
    out = git(path, "worktree", "list", "--porcelain") or ""
    cur = {}
    for line in out.splitlines() + [""]:
        if not line:
            if cur.get("worktree") and cur["worktree"] != str(path):
                p = cur["worktree"]; expected = str(R / f"{name}.worktrees") + "/"
                state = "prunable" if "prunable" in cur else ("missing" if not os.path.exists(p) else "ok")
                if not p.startswith((expected, T3)) or state != "ok":
                    wt.append((name, p, cur.get("branch", "detached").replace("refs/heads/", ""), state))
            cur = {}; continue
        k, _, v = line.partition(" "); cur[k] = v or True
c = collections.Counter(r[0] for r in rows)
print("# Inventory", dict(c))
print("\n## Worktrees outside <project>.worktrees/ or broken (primary)")
for w in wt: print("|", " | ".join(w), "|")
print("\n## Top-level entries that are not main checkouts or sidecars")
for r in rows:
    if r[0] not in ("main", "sidecar"): print("|", " | ".join(r), "|")
