# Practice Watch model selection (owner, 2026-12-11)

Run `bin/practice-watch select-model --json` before drafting each weekly digest. Never trust stale cached usage (`>480 s` reads `unknown`); `unknown` counts as precondition not met and falls through.

1. **Neon** (`antigravity` / `gemini-4-neon`) when Gemini weekly remaining ≥ 50% and 5-hour remaining > 15%.
2. **Opus** (`claudeAgent` / `claude-opus-5-5`) when Claude weekly remaining ≥ 10% and 5-hour remaining > 15%.
3. **Sol** (`codex` / `gpt-6.1-sol`, never 6.2) otherwise.

## Split-dispatcher layout

Keep the Friday scheduled entry thread on Sol so it checks fresh budgets cheaply and delegates bulk raw-source reading (inbox diffs, video transcripts, web discovery, GitHub network) off the lead thread. Then delegate editorial curation, synthesis, ranking, and legibility to the selected lead model (Neon or Opus) via `delegate_task`, or finish locally when Sol is selected.

A scheduled run inherits whatever model its thread is on, and a thread cannot change its own model mid-turn (retro 2026-12-18: the Dec 18 run dispatched on Neon and never opened the kit). So read the thread's model first (`t3_thread_configure` with no arguments) and record it in the header. If it is not Sol, hand the whole dispatcher run, through the rendered HTML, to one `delegate_task` child on Sol, then do only the `open_mockup` step yourself. The run is not done until `open_mockup` returns "Mock-up launcher opened."; if it cannot, the summary's first line says so and names the model to switch the thread to.

Record the `select-model` timestamp, observed percentages, and any probe errors in the digest header. Because Antigravity ACP currently disables `mockup-host` `open_mockup`, when Neon curates the digest the Sol parent dispatcher opens the rendered HTML review via `open_mockup`.

## Acceptance test (`bin/tests/test_practice_watch.py`)

Given mocked usage fixtures:
- `(50% Gem weekly, 80% 5h; 80% Cla weekly, 80% 5h)` selects **Neon** (`antigravity` / `gemini-4-neon`).
- `(49% Gem; 10% Cla, 80% 5h)` selects **Opus** (`claudeAgent` / `claude-opus-5-5`).
- `(49% Gem; 9% Cla)` selects **Sol** (`codex` / `gpt-6.1-sol`).
- `(80% Gem weekly, 15% 5h; 50% Cla, 16% 5h)` falls through to **Opus**; `(80% Gem, 15% 5h; 50% Cla, 15% 5h)` falls through to **Sol**.
- `(unknown Gem; 40% Cla, 80% 5h)` selects **Opus** with `gemini` error logged; `(both unknown)` selects **Sol** with both errors logged.
