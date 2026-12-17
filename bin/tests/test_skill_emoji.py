"""Every skill has one emoji of its own (owner, 2026-12-17, Q-52).

Each SKILL.md names its emoji in metadata.emoji. No two skills share one, and none reuses a docs
marker from docs/lexicon.md, so a thread title or a list can name a skill by its emoji alone.
"""
from pathlib import Path
import unittest

import yaml

ROOT = Path(__file__).resolve().parents[2]
MARKERS = {"🧪", "⏱", "👤", "⚠", "💰", "🛡", "🧠", "🧭"}


def emojis():
    out = {}
    for page in sorted((ROOT / "skills").glob("*/SKILL.md")):
        front = yaml.safe_load(page.read_text().split("---")[1]) or {}
        out[page.parent.name] = (front.get("metadata") or {}).get("emoji")
    return out


class SkillEmojiTest(unittest.TestCase):
    def test_every_skill_names_one_emoji(self):
        missing = [name for name, emoji in emojis().items() if not emoji or emoji.isascii()]
        self.assertEqual(missing, [], "add metadata.emoji to these skills")

    def test_no_two_skills_share_an_emoji(self):
        seen = {}
        for name, emoji in emojis().items():
            seen.setdefault(emoji, []).append(name)
        shared = {emoji: names for emoji, names in seen.items() if len(names) > 1}
        self.assertEqual(shared, {})

    def test_no_skill_reuses_a_docs_marker(self):
        reused = {name: emoji for name, emoji in emojis().items() if emoji in MARKERS}
        self.assertEqual(reused, {})


if __name__ == "__main__":
    unittest.main()
