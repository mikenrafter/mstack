---
name: asking-for-secrets
metadata:
  emoji: "🔑"
description: >-
  Use when asking the owner for a password, token, login, or other credential.
---

# Ask for a secret

Use T3 `request_secret` with one card per secret value. Multi-field cards
showed one slot on 2026-11-28. Name the value and account in the card's
`label` (for example, `PodWise password`). Use `placeholder` to show the
expected format and `reason` to say in one sentence how the value will be
used. Ask for an email or username in chat, or skip the question if the
owner can enter it in the browser.

If the card is declined twice, stop sending cards and offer to let the
owner enter the credential in the browser. Before taking a screenshot or
snapshot, clear every visible filled credential field, including email.
If you cannot clear the fields, skip the capture.
