# Cut pass

Skills grow by default, so every practice watch also proposes cuts (owner, 2026-12-18, on a quarterly
cut pass: "quarterly is far far too infrequent I think this belongs inside the practice watch though I
am still working in single player rather than multiplayer so it will change at a future point
presumably").

## Candidates

Look for candidates in this order, and cite the evidence for each one:

1. **A rule a check now enforces.** If a test, lint or hook already catches what a paragraph of a skill
   asks for, the paragraph can go. Name the check and the paragraph.
2. **A skill nobody loaded.** `~/.claude.json` keeps `skillUsage` (`usageCount`, `lastUsedAt` in epoch
   milliseconds) per skill. A skill with no load in four weeks is a candidate. Usage counts only Claude
   sessions, so check Codex and Antigravity transcripts before proposing to cut a whole skill.
3. **Text over its word cap, or close to it.** `bin/tests/test_skill_word_caps.py` lists the caps.
   Moving text into a reference is not a cut; say which it is.
4. **A rule the owner reversed.** Check the verdict ledger (`bin/practice-watch verdicts check
   --query "<rule>"`) for a later ruling that contradicts it.

```sh
python3 -c 'import json,time; u=json.load(open("'"$HOME"'/.claude.json")).get("skillUsage",{}); \
  [print(k, v.get("usageCount"), round((time.time()*1000-v.get("lastUsedAt",0))/864e5)) \
   for k,v in sorted(u.items(), key=lambda kv: kv[1].get("lastUsedAt",0))]'
```

## In the review

Put at most five cut cards in Workflow improvements. Each card quotes the text to delete, names its
file and line, gives the evidence above, and offers the choices Cut, Shorten, Keep and Discuss. Edit
nothing until the owner approves the exact cut. The owner works alone for now; when other people use
mstack, a skill one person never loads may still be needed by another.
