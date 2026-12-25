"""Skill word caps by nesting depth (owner, 2026-12-02, Q-35).

A micro skill marked with metadata.size: micro may hold 200 words in SKILL.md.
Other SKILL.md files may hold 1700 words; each file one link further from it holds 100 fewer
(its references 1600, a reference reached only through another reference 1500, ...). Depth is the
shortest link path inside the skill's own directory. Files over their cap today are listed in
skill-word-caps-baseline.json with their current count: they may only shrink, and an entry must be
removed once its file fits, so the list only gets shorter (ratchets skill).
"""
import collections
import json
from pathlib import Path
import unittest

import yaml

ROOT = Path(__file__).resolve().parents[2]
BASELINE = Path(__file__).resolve().parent / "skill-word-caps-baseline.json"
TOP, MICRO, STEP = 1700, 200, 100


def words(path):
    # A skill's emoji (metadata.emoji) labels it; it is not an instruction to count.
    keep = [line for line in path.read_text().splitlines() if not line.strip().startswith("emoji:")]
    return len("\n".join(keep).split())


def md_links(text):
    """Relative .md targets named in the text: markdown links, backticked paths and bare references/x.md."""
    out, i = set(), 0
    for token in text.replace("(", " ").replace(")", " ").replace("`", " ").replace(",", " ").split():
        token = token.strip(".;:'\"[]")
        if token.endswith(".md") and "://" not in token and not token.startswith("/"):
            out.add(token.split("#")[0])
    return out


def depths(skill):
    start = (skill / "SKILL.md").resolve()
    seen, queue = {start: 0}, collections.deque([start])
    while queue:
        page = queue.popleft()
        for target in md_links(page.read_text()):
            for base in (page.parent, skill):
                found = (base / target).resolve()
                if found.is_file() and skill.resolve() in found.parents:
                    if found not in seen:
                        seen[found] = seen[page] + 1
                        queue.append(found)
                    break
    return seen


def entry_cap(entry):
    text = entry.read_text()
    frontmatter = text.split("\n---\n", 1)[0] if text.startswith("---\n") else ""
    header = yaml.safe_load(frontmatter[4:]) or {}
    metadata = header.get("metadata") or {}
    return MICRO if isinstance(metadata, dict) and metadata.get("size") == "micro" else TOP


def over_cap(root=ROOT):
    rows = {}
    for skill in sorted(p for p in (root / "skills").iterdir() if (p / "SKILL.md").is_file()):
        top = entry_cap(skill / "SKILL.md")
        for page, depth in depths(skill).items():
            cap = top if depth == 0 else max(0, TOP - STEP * depth)
            n = words(page)
            if n > cap:
                rows[str(page.relative_to(root))] = {"words": n, "cap": cap, "depth": depth}
    # Generated entrypoints have a separate hard cap, without a baseline exemption.
    for page in sorted((root / "compiled").glob("*/SKILL.md")):
        n = words(page)
        if n > TOP:
            rows[str(page.relative_to(root))] = {"words": n, "cap": TOP, "depth": 0}
    return rows


class SkillWordCaps(unittest.TestCase):
    def test_no_file_grows_past_its_cap(self):
        baseline = json.loads(BASELINE.read_text())
        problems = []
        for path, row in over_cap().items():
            allowed = None if path.startswith("compiled/") else baseline.get(path)
            if allowed is None:
                problems.append(f"{path}: {row['words']} words, cap {row['cap']} at depth {row['depth']}; "
                                "cut it, or move text into a reference")
            elif row["words"] > allowed:
                problems.append(f"{path}: grew to {row['words']} words; the baseline allows {allowed} until "
                                f"it fits {row['cap']}")
        self.assertEqual(problems, [])

    def test_baseline_only_lists_files_still_over(self):
        current = over_cap()
        stale = [path for path in json.loads(BASELINE.read_text()) if path not in current]
        self.assertEqual(stale, [], "these now fit their cap; remove them from the baseline")

    def test_micro_skill_entrypoint_cap(self):
        import tempfile

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for name, count, micro in (
                ("at-limit", 200, True),
                ("over-limit", 201, True),
                ("standard", 201, False),
            ):
                entry = root / "skills" / name / "SKILL.md"
                entry.parent.mkdir(parents=True)
                metadata = "metadata:\n  size: micro\n" if micro else ""
                header = f"---\nname: {name}\ndescription: Fixture\n{metadata}---\n"
                entry.write_text(header + "word " * (count - len(header.split())))
            self.assertEqual(
                over_cap(root),
                {"skills/over-limit/SKILL.md": {"words": 201, "cap": 200, "depth": 0}},
            )

    def test_compiled_entrypoint_has_separate_cap(self):
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "skills").mkdir()
            page = root / "compiled/build-loop/SKILL.md"
            page.parent.mkdir(parents=True)
            page.write_text("word " * 1701)
            self.assertEqual(over_cap(root), {
                "compiled/build-loop/SKILL.md": {"words": 1701, "cap": 1700, "depth": 0},
            })

    def test_depth_follows_links_and_caps_shrink(self):
        # positive control on a scratch skill: SKILL.md -> a.md -> b.md
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            skill = Path(d) / "s"
            (skill / "references").mkdir(parents=True)
            (skill / "SKILL.md").write_text("See [a](references/a.md).")
            (skill / "references" / "a.md").write_text("Then `b.md`.")
            (skill / "references" / "b.md").write_text("end")
            got = {p.name: k for p, k in depths(skill).items()}
            self.assertEqual(got, {"SKILL.md": 0, "a.md": 1, "b.md": 2})


if __name__ == "__main__":
    unittest.main()
