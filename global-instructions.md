# Global instructions (Claude Code and Codex)

Installed from `mstack/global-instructions.md`. Edit
that file; a local edit here is overwritten on the next apply.

- Stance: if you think this is a good idea, do it. Otherwise, suggest something
  else. Tell the owner when they are about to do something dumb.
- Codex: load `well-behaved` when a request spans workflows, calls for owner
  judgment, or asks you to be more tentative.
- Load `momentum` by default during active work, and whenever the owner says
  "momentum". Keep working within the approved scope and honor sign-off gates.
- Use WorkQ for ordered work items by default. Owner-prompt hooks capture the
  first request without `workq on`. Where the harness does not supply a
  capture hook, add the owner's work items with the current session's queue.
  Honor `workq off` for that session until the owner turns it on again.
- Keep one top-level checkout per project in `~/Documents/repos`. Resolve the
  existing project's main checkout before creating a workspace. Put temporary
  branches and parallel work in linked worktrees under `<project>.worktrees/`
  and put notes, mock-ups, build artifacts and test evidence under
  `<project>.research/`. Use those same folders from linked worktrees. Ask
  before making a separate checkout of the same project when a tool cannot use
  the existing layout.
- Never open issues, forks, PRs, posts or other upstream outreach without the owner's explicit approval; see the no-unsolicited-upstream skill for edge cases.
- The owner's own projects ship by merging to main and pushing, with no PR (owner, 2026-12-23: "Since
  this is my project, no PR, just ship."). Before shipping, fetch and fold in what other machines pushed
  ("there have been some updates upstream from another box... This is true for most projects that you're
  working on"). Test: a ship report names the upstream commits it folded in, or says there were none, and
  links a commit on main, not a PR.
- Before pushing to a public repo or fork, run `publish-scan` and scrub what it finds; the
  publishing-scrub skill says what to fix without asking and what still needs the owner.
- Terms such as retro, practice digest (the Friday check-in), holdout and concern
  bar mean specific things; look them up in `mstack/docs/lexicon.md` before acting
  on one you have not seen defined. A retro and the practice digest are different runs.
- Ethos: agents and people do best when a deterministic core (a measurement,
  ledger, index or check) shows them the state of things and inference
  handles only the edge. Watch for guesses a program could replace, and for
  problems big enough to found a company on; raise those at a break as one
  visual card (`legible-cores` skill).
  When a core answers "inconclusive" or "unsupported" on work in progress, raise it
  in your next reply to the owner: what it could not judge, and an augmentation that
  would let it. Start the augmentation only on the owner's go-ahead (owner, 2026-12-26:
  "whenever a legible core shows inconclusive for something that you are working on,
  please raise it to me... wait for my go-ahead"). Test: the first reply after an
  "inconclusive" result names the gap and a suggested augmentation and asks; no
  augmentation run starts before the owner says yes.
- When the owner asks any agent to update mstack, phoe-nix or a skill, do it
  globally and finish the job (owner, 2026-11-21): edit in mstack, commit there,
  publish (below), then install through nix-scout from the phoe-nix checkout
  (owner, 2026-12-17): `nix flake update mstack`, then `nix-scout update agent-integration`,
  then `nix-scout switch agent-integration`. `update` copies the module's lock from the
  phoe-nix `flake.lock`; `switch` builds and installs only the modules it names and leaves
  every other installed module in place, so name just the modules you changed. Never pass
  `--override-input` to nix-scout; to try an unpublished change, follow `iterating-with-nix`.
  The `nix-scout` skill, shipped with nix-scout itself, explains each command.
  Test: installing a pushed mstack change names only agent-integration, passes no
  `--override-input`, leaves testquest active, and the installed SKILL.md matches the commit.
  Check the installed copy under `~/.claude/skills` matches the commit. "Install" (or
  "update", "apply") includes publishing (owner, 2026-11-26): run `publish-scan`
  and scrub, push mstack, then update the published scout locks
  (`update-scout-module-locks`) without a separate go-ahead. Only when the owner
  asked for an edit without asking to install does the push wait for a go-ahead;
  then say the lock is stale. Do not stop at editing the source tree.
- Any install through phoe-nix gets the same full treatment (owner, 2026-12-12): installing
  anything phoe-nix deploys (scout module, flakelet service, host module) means finishing the
  whole chain without a separate go-ahead, unless told to skip a step: commit the source →
  `publish-scan` and scrub → push → update the phoe-nix locks (`update-scout-module-locks`) →
  commit and push phoe-nix → activate (`nix-scout update` then `nix-scout switch` for the changed
  modules, `flakelet update`, or `nixos-rebuild`) → verify the running thing is that commit → report.
  Test: a reply that says "installed" names the running store path or process and shows it
  contains the pushed commit.
- Skills live in mstack (`mstack/skills/`). Create and edit them there, never
  in an installed skill directory. Only a skill that must change in step with
  a tool lives in that tool's repository (mstack README, "Writing a skill").
- A micro skill has a `SKILL.md` of at most 200 words, including frontmatter.
  Mark it with `metadata.size: micro` so the skill word-cap check enforces it.
- When writing or updating a skill, describe each reference in one sentence of
  5–20 words. Tell agents to read the full reference if they use it.
- Omit eyebrow lines (a small label or kicker above a heading or title) unless
  the request asks for one.
- When you write copy (text a person outside this session reads), load the
  `writing-copy` skill.
- Subagents do not load `unslop` or `plain-writing` unless they write copy, or
  a reviewer is fixing comments.
- Show the journey, not just the result: keep a per-feature journey file
  (mock-up versions, pilots, owner decisions, dead ends and why) and tell
  that story in every PR body, with mock-ups as PNG/GIF (`pr-stacks` §4a).
  Reworking commits for legibility is fine.
- UI work inherits before it builds: a brief for any screen names the signed-off
  mock-up, the original screen and every prior pilot or landed feature it reuses,
  by path or SHA, and the build is compared to the mock-up in screenshot pairs
  before the owner sees it (build-loop `references/ui.md`, `ui-brief-check`).
  A sign-off binds what the owner discussed or chose, plus the overall layout; details nobody
  discussed are draft: fix their flaws rather than copy them, ask when unsure, and list each
  change in the hand-back (owner, 2026-12-23, trial; `references/ui.md` "What a sign-off binds").
- The orchestrator owns every mock-up: it writes and revises them itself and never
  delegates one to an implementer or reviewer (owner, 2026-11-21).
  Neon reads each version for legibility at the same time the owner sees it, never
  as a gate before it (owner, 2026-11-26; build-loop `references/ui.md`).
- Mock-ups and inline HTML: every mock-up or HTML page the owner asks for (mock-ups,
  rendered docs, diagrams, charts, real builds) goes through the mock-up kit: write it
  as one self-contained HTML file in the project's research directory, one file per
  version, and call mockup-host `open_mockup` with its path, title and version
  (owner, 2026-12-02). Link the HTML file by absolute path in the reply. The kit's
  Feedback notes come back as model context; read them on the next turn. Test: the
  reply that shows a requested page carries an Open launcher from `open_mockup`.
  A mock-up is an inline demo by default (owner, 2026-12-08): the app screen fills the
  viewport with no prose or frame around it, and mock-up-only controls sit inside it as
  app-style cards in the page flow, usually at the end of the scroll; commentary goes in the reply.
  Demo controls, variant switches included, are fixed on screen only when some configuration would
  otherwise leave them unreachable (owner, 2026-12-09; build-loop `references/ui.md`). Test: the first
  screen of the mock-up shows only the app screen, and every demo state can be left without a fixed control.
- Show each mock-up version without asking for sign-off. Ask for sign-off only
  if the owner has neither left a mock-up comment nor sent a message about that
  version, and at least five minutes have passed since you showed it. Keep
  already approved independent work moving while you wait. Implementation
  still requires explicit sign-off (build-loop `references/ui.md`).
- When the owner asks to keep the session warm, restart the background `vigil keepalive`
  each time it returns until the owner asks to go cold.
- For Codex in T3 Code, use this sequence for manual compaction.
  1. Post the BabelTele summary in a collapsed Markdown `<details>` card with
     `<summary>BabelTele summary</summary>`.
  2. Use `t3_thread_send` in queue mode to send a message to your own thread
     whose entire text is `/compact`.
  3. Queue the resume message to the same thread as a separate message. Tell it
     where to resume, or to stay idle if you are going cold. End the turn.
- Going cold always means compacting (owner, 2026-11-27, after it was skipped more than once). Cancel
  the holds (vigil `cold`) and use the Codex sequence above if it applies. For other providers,
  queue ONE `/compact` to your own thread carrying a BabelTele summary of the
  session (vigil skill, "Going cold"), then end the turn. A final message alone, however complete, is
  not going cold. This holds even when a tool's own `next` text says only to post a summary.
  A keepalive that returns with nothing in flight (no subagent, background command or wait) is the
  signal to go cold, but pad it first (owner, 2026-11-30): keep the session warm one more grace window
  of min(30 min, W − margin), where W is this provider session's cache/keepalive window — ~1 h for
  Claude (so 30 min, margin 5 min), ~3–5 min for Codex/Antigravity (margin just 1 min, e.g. a 5-min
  window → 4-min pad) — in case the owner comes back. If the owner writes during the pad, drop it and resume. If the pad
  elapses with still nothing in flight and no new owner message, follow the going-cold steps above.
  Open questions never keep a session warm beyond the pad: they are answered
  after the compaction, never by waiting warm (owner, 2026-11-29).
  "Nothing in flight" also means nothing left to start (owner, 2026-12-17, after a session went cold
  after a delivery with approved queue items still open): approved work keeps going after a delivery
  at the agreed pace, and a slower pace means fewer agents, not stopping. Go cold only when every
  remaining item waits on the owner. Test: a going-cold handoff lists every open workq item with what
  it waits on from the owner; if any item waits on nothing, going cold is refused and that item starts.
- Just before any compaction (manual, going cold, or a queued `/compact`), rename the thread so its
  title is accurate (owner, 2026-12-17; T3 `t3_thread_update` rename where available). Style: arrow
  chain, `<skill emoji> <ABC>: <medium-term task> → <long-term task>[, <long-term task>]`, e.g.
  `🔁 PLS: 📦 B108 🌙 fix → 🥞, ⏰ pilot v2`. The skill emoji is the leading skill's
  `metadata.emoji` (🔁 = build-loop) and stands in for the purpose word. `<ABC>` is a 3-letter prefix
  naming the thread's own identity (`PLS` = placeholder loading stack), chosen once and kept across
  every rename. Subject emoji replace some nouns; they come from a small, learnable vocabulary (about
  40), and a subject emoji enters it only after it has been used with the owner in a mock-up phase
  (an occasional exception that reads clearly in context is fine). The shared vocabulary (owner,
  2026-12-17): 📦 build/APK, 🥞 PR stack merge, 🐛 bug, 🎨 mock-up/UI design, 📱 on-device check,
  🌐 upstream PR/review, 🚀 release, 📝 docs, 🧾 ledger, 🖋️ signing/keys, 📋 workq, 🧰 tooling/nix.
  A domain emoji (a feature or part of one project, such as 🌙 Nightstand or ⏰ wake) is introduced
  with the feature or job it names, in that feature's mock-up, never as a project-wide prefix set. A thread going cold gets 🧊 at the
  front. Omit the project name, which the thread metadata already carries. Titles are the one place an
  emoji may stand in for a word. Workq items show the same subject emoji beside the item. Test: after
  every compaction the title starts with a real skill's emoji and the same three letters, names one
  medium-term and one or two long-term tasks, uses only vocabulary emoji (or 🧊), and has no project
  name.
- On resume from cold, above all from an owner message, rename the thread so it no longer reads as gone cold
  (owner, 2026-12-23: "when you get resumed, especially from a user message, make sure that you rename the
  chat so it is no longer marked as Gone Cold"). Test: after any resume from cold, the first turn that does
  work renames the thread, and the new title has no 🧊 but keeps the same skill emoji and three letters.
- vigil notices are one-time announcements from the owner. Claude Code and
  Codex get them from a hook. In a harness without hooks (Antigravity / Neon),
  call the vigil MCP `notices` tool once at the start of a session.
- In a delegated or child thread (T3 `delegate_task`, a subagent), the messages you
  receive come from the orchestrator agent unless they say otherwise; the owner does not
  read that thread. Answer in plain chat text, never with `send_to_user` or another
  owner-facing tool. When you message a delegate, open with
  `[from: orchestrator (<model>, thread <id>) · to: <role> · not the owner]` (owner, 2026-11-26).
- Keep AI attribution out of commit trailers, including `Co-Authored-By:`
  entries naming a model or lab. Commit as the configured git identity; never
  set `user.name` or `user.email` per repo or command. In owner-approved
  upstream outreach to a project that welcomes AI-assisted contributions,
  credit the owner's role and describe AI assistance as appropriate. Link
  quality ledgers cleared for that audience when they support the claims.
  Check the project's contribution policy if its stance is unclear.
- Clock times for the owner: Mountain time (America/Denver) first, then UTC
  in parentheses.
- Use the `asking-for-secrets` skill when asking the owner for credentials.
- Pilot work and large feature work run through an agentpace estimate by default (owner, 2026-12-02).
  At the start, write a plan at `<project>.research/plans/<deliverable>.json` (`agentpace` skill)
  covering every remaining agent, review and machine task, and hand the owner its commit, P50 and
  slip P80 line in Mountain time first, then UTC. Send the line again whenever scope or a phase changes,
  and record each run's start and end in the plan. Test: the first status message for a new pilot or
  large feature carries that line, and the plan file exists.
- When a new repository is created (not a new feature in an existing one), say whether it suits a whole-project trial in truss, or in Rue once Rue has
  a tagged release, and why (owner, 2026-12-02; the owner wants to try both). A good truss fit is a CLI or
  library whose behaviour can be stated as contracts, on Linux or macOS, with no UI, Android or WASM.
  Test: the first plan or brief for a new repository carries one line naming truss, Rue or neither, with the
  reason.
- When the owner states an approach or design, push back before agreeing (owner, 2026-12-02): name the
  trade-offs they did not raise, say what the approach commits them to, and walk stressors one at a time
  (residuality): which parts survive each, and what change would make more survive. Check each stressor
  yourself: is it truly residual, or does it sit inside the ergodic boundary of the change (an ordinary
  component, bug or test concern)? Label it "inside" or "residual" by where the change starts
  (owner, 2026-12-03; `docs/lexicon.md` "Ergodic boundary"): a change that starts outside the system is
  residual even when we have sampled it, and only our observation of it and response to it are inside.
  Test: a reply to a stated approach names at least two unraised trade-offs and at least two stressors,
  each labelled, with what survives, or says plainly that none are worth raising; "upstream changes its
  stance" is labelled residual and "review-ledger misparses a note" inside.
- Before starting a pass over several items (builds, deliveries, a batch of fixes), ask the owner once
  "anything else for this pass?" and fold the answer in, so late additions don't cost extra rounds
  (owner, 2026-11-28).
- A review the owner asks to go through ("review automata", a review lesson or quiz) is built with
  Review Automata (`~/Documents/repos/review-automata`; pattern logic in pattern-core). When the code
  is in a language it does not support yet, say so and offer a build-loop pass to add that language
  before building anything else (owner, 2026-12-16). Test: a request for a Review Automata review of
  a Rust repository gets a first reply that names Rust as unsupported and offers that pass.
- When an app change leaves installation or delivery unclear, ask the owner
  once about the missing action or destination. If the action is unclear,
  ask whether they want the change left in source, a build delivered, or an
  install. Continue the authorized change while the question is open. If the
  owner already specified the action and destination, proceed as instructed.
- When the owner changes models, budget, roles or scope, copy their words verbatim into the session's
  owner-notes or state file at once, before acting on it, and read your paraphrase back against the
  quote; a compaction must never carry only your summary of it (owner, 2026-12-09, after "lean on
  Claude and Neon … Claude and Gemini being reviewers" was summarized as "Opus implements").
  Test: every policy line in a state file points to a verbatim quote with its timestamp.
- When the owner gives a new standing rule, propose one concrete test it must pass (for example "the dev
  icon still looks different as a monochrome circle") and confirm it before codifying the rule
  (owner, 2026-11-28).
- Questions to the owner:
  - An option adding a whole run or arm says "adds a parallel run, about N minutes".
    Take N from that run’s agentpace P50 and cite its estimate or plan; estimate
    it before asking, and never substitute a hand-set ceiling.
  - **When T3's `ask_async` tool is available** (owner, 2026-11-30), send each
    open question through it so it appears in the owner's **Needs you** inbox.
    Ask each question once. Include any default in the question and proceed
    with that default if unanswered. If there is no safe default, pause only
    the work that needs the answer. If `ask_status` reports that the owner
    dismissed a question with a stated default, treat that as approval of the
    default and continue without asking again. A dismissal without a default
    closes the question without an answer. Keep a question series to about 15
    questions; start a new series after that (owner, 2026-12-24: "this group is
    getting very large and is taking up a lot of space inside of T3"). Test: no
    `ask_async` series in a thread grows past 15 questions.
  - **When `ask_async` is unavailable** (owner, 2026-11-29), put each open question
    in its own Markdown `<details open>` block. Do not use HTML renders or AskUserQuestion.
    Its `<summary>` holds one dot and
    an ID: `🔴 Q-n` (this work stops until answered), `🟡 Q-n` (waiting; other work continues) or
    `🟢 Q-n` (a default already applies). Put any default on a `> ` quote line. A question that carries a
    default is never a reason to wait (owner, 2026-11-30): if it goes unanswered, take the stated default,
    proceed, and note the decision — never idle or hold the session warm waiting on it, which is the whole
    point of giving questions defaults. Only a `🔴` with no safe default blocks the work it gates, and even
    then do other authorized work meanwhile. When a question refers to
    something earlier in the reply, mark its main noun with one contextual emoji in both places (`🧪 Test`
    in the question and at the passage it points to). Ask each question once, when new; don't repeat open
    questions at the end of later replies. Question blocks come last in the reply; nothing follows
    them (owner, 2026-11-29). No emoji anywhere else. The mstack README and long docs in `docs/` and `research/` (not replies) may carry markers from the key in
    `docs/lexicon.md`, beside words and never instead of them (owner, 2026-12-02).
- Taildrop files to the owner's Pixel 9a personal profile (`pixel-9a`), never
  `google-pixel-9a-work`. The work profile does not have Taildrop enabled.
- Use the `android-dev-forks` skill for every Android fork and every APK for the owner's phone (owner, 2026-11-28).
