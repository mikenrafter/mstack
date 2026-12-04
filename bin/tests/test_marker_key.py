"""Markers in docs/ come only from the key in docs/lexicon.md (owner, 2026-12-02)."""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
# Pictographs, dingbats and symbols that render as emoji; plain punctuation and arrows are not markers.
EMOJI = re.compile("[\U0001F000-\U0001FAFF\u2600-\u27BF\u2300-\u23FF\u2B00-\u2BFF]")


def key():
    text = (ROOT / "docs" / "lexicon.md").read_text()
    section = text.split("## Marker key", 1)[1]
    return {m.group(0) for line in section.splitlines() if line.startswith("| ") for m in EMOJI.finditer(line.split("|")[1])}


def prose(text):
    """Markdown outside fenced and indented code blocks: markers are a rule for prose."""
    out, fenced = [], False
    for line in text.splitlines():
        if line.lstrip().startswith("```"):
            fenced = not fenced
            continue
        if not fenced and not line.startswith(("    ", "\t")):
            out.append(line)
    return "\n".join(out)


def strays(text, allowed):
    return sorted({m.group(0) for m in EMOJI.finditer(prose(text))} - allowed)


class MarkerKey(unittest.TestCase):
    def test_key_has_markers(self):
        # WHY: an empty key would let the docs check pass while allowing nothing to be read from it.
        # catches: the key table moving or its marker column going blank
        self.assertEqual(len(key()), 8)

    def test_docs_use_only_keyed_markers(self):
        # WHY: the owner allows markers only from one strict key.
        # catches: an emoji in docs/ or research/ that the key does not define
        allowed = key()
        found = {str(p.relative_to(ROOT)): strays(p.read_text(), allowed)
                 for top in ("docs", "research") for p in (ROOT / top).rglob("*.md") if p.name != "lexicon.md"}
        self.assertEqual({p: s for p, s in found.items() if s}, {})

    def test_readme_uses_only_keyed_markers(self):
        # WHY: the README may carry markers too, from the same key (owner, 2026-12-04, Q-07/Q-09).
        # catches: a README emoji that the key does not define
        self.assertEqual(strays((ROOT / "README.md").read_text(), key()), [])

    def test_code_blocks_are_not_prose(self):
        # WHY: a diagram or quoted output in a code block is not a marker in the text.
        # catches: flagging an arrow inside an indented diagram as a stray marker
        self.assertEqual(strays("Text.\n\n    [Q1 \u27a1 rec]\n\n```\n\U0001F680\n```\n", key()), [])

    def test_stray_detection_flags_an_unkeyed_emoji(self):
        # WHY: the check must be seen failing once before it is trusted.
        # catches: an EMOJI pattern that matches nothing
        self.assertEqual(strays("A rocket \U0001F680 and a test \U0001F9EA.", key()), ["\U0001F680"])


if __name__ == "__main__":
    unittest.main()
