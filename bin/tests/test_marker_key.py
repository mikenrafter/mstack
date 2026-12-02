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


def strays(text, allowed):
    return sorted({m.group(0) for m in EMOJI.finditer(text)} - allowed)


class MarkerKey(unittest.TestCase):
    def test_key_has_markers(self):
        # WHY: an empty key would let the docs check pass while allowing nothing to be read from it.
        # catches: the key table moving or its marker column going blank
        self.assertEqual(len(key()), 4)

    def test_docs_use_only_keyed_markers(self):
        # WHY: the owner allows markers only from one strict key.
        # catches: an emoji in docs/ that the key does not define
        allowed = key()
        found = {str(p.relative_to(ROOT)): strays(p.read_text(), allowed)
                 for p in (ROOT / "docs").rglob("*.md") if p.name != "lexicon.md"}
        self.assertEqual({p: s for p, s in found.items() if s}, {})

    def test_stray_detection_flags_an_unkeyed_emoji(self):
        # WHY: the check must be seen failing once before it is trusted.
        # catches: an EMOJI pattern that matches nothing
        self.assertEqual(strays("A rocket \U0001F680 and a test \U0001F9EA.", key()), ["\U0001F680"])


if __name__ == "__main__":
    unittest.main()
