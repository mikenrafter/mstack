# build-loop reference: UI work (briefs, inheritance, fidelity)

Source: edge alarms/timelines pilot (owner, 2026-11-19, m233). The implementer had the signed-off
mock-ups but rebuilt toggles, list rows, chart annotations and the hypnogram from scratch. The app
and two earlier pilots already did all of these correctly. The owner caught it from screenshots.

## The rule

UI work inherits before it builds. A UI brief names every source the screen inherits from, and
the implementer reuses that code. New code covers only what the mock-up adds.

## Who makes the mock-up

The orchestrator, always (owner, 2026-11-21). It writes and revises every mock-up version itself,
shows it through the mock-up kit (below) and gets sign-off. Implementation starts after
the owner explicitly signs off on the mock-up.

**Showing a mock-up (owner, 2026-12-02).** Every mock-up, real build or other HTML page the owner
asks for goes through the mock-up kit (mstack `tools/mockup-host`, installed by agent-integration as
`mockup-host-mcp`): one self-contained HTML file per version under the project's research
directory, opened with `open_mockup {path, title, version, halfway}`. Leave `halfway` at `auto` (a notice only on pages at least four screens tall), or set `off` for short or quickly iterated mock-ups and `on` for long reviews. The owner taps **Open** for the full
screen and **Feedback** to leave numbered notes, which arrive as model context. Link the HTML
file by absolute path in the reply. Test: the reply carries an Open launcher from `open_mockup`.

**Inline demo is the default (owner, 2026-12-08).** A mock-up is the app screen itself, filling
the viewport: no heading or prose above or below it, and no phone frame. Controls that exist only
for the mock-up (layout variants, state switches, alternative defaults) go inside the screen's own
scroll as app-style cards, in the page flow, usually at the end of the scroll. All commentary goes
in the reply, never on the page. When the owner wants variants side by side, keep one inline demo and
add a control inside it that switches between the variants. Demo controls are not pinned: a fixed bar
makes it hard to feel the app, and having to scroll to the controls is preferred. Fix a control on
screen only when some configuration would leave it unreachable, such as a full-screen state with no
way out (owner, 2026-12-09). Test: the first screen of the mock-up shows only the app screen, with no
text outside it, and every demo state can be left without a fixed control.

Show the version without asking for sign-off. Ask for sign-off only if the owner
has neither left a mock-up comment nor sent a message about that version, and at
least five minutes have passed since you showed it. Keep already approved
independent work moving. Silence and feedback without explicit sign-off leave
the implementation gate in place.

Every page for T3 leaves about 6rem below its last card for the mobile navigation. Never put a mock-up step in an implementer or
reviewer brief; an implementer that needs a design change asks the orchestrator.

**Neon reads each mock-up round, alongside the owner (owner, 2026-11-21; parallel since 2026-11-26).**
Neon (Gemini Neon, `delegate_task`) lays out output very legibly, and reading even a little of it
makes the orchestrator write to the owner more clearly. Neon and the owner catch different things,
so neither waits for the other: show the owner each mock-up version as soon as it renders, and in
the same turn send Neon the HTML path and the note you sent. Neon writes and edits nothing.
It returns:

1. what a first-time reader sees first, second and third, and what they will miss;
2. labels, copy or groupings it found unclear, each with a rewrite;
3. its own version of the note to the owner.

When Neon answers, read all of it, set it beside the owner's feedback and fold both into the next
version yourself; Neon's note is input, not the message. Tell the owner which of Neon's points you
took and which you left, briefly, with the next version. The pass is advisory and runs alongside
the Claude agent cap. Skip it, and say so in the note, when vigil advice shows the Antigravity
budget past 90%. If Neon has not answered within about 10 minutes, carry on without it. Neon does
not write mock-ups (rule above), and its brief carries the Neon brief lines in `quirks-neon.md`.

**Notes that arrive mid-review go on a next-version list (owner, 2026-12-02 retro).** Number every
owner note and Neon point that arrives while a version is out, and show that numbered list with the
next version: done, changed, or not taken and why. One version absorbs a batch of notes; a note never
waits for a later version without being listed.

**After the mock-up stage: the must-have test (owner, 2026-12-02; after Ryan Singer, Shape Up).** Once a
mock-up is signed off, a new ask during a build goes on that list unless the current version cannot
answer its review question without it. Ask the owner when it is ambiguous; inside a mock-up, asks land
at once.

**Each UI slice names its verification (owner, 2026-12-02; after Dex Horthy, HumanLayer).** The brief
lists, per slice, the mock-up states it delivers and how each is checked (a screenshot pair at a stated
width, an interaction). When the slice lands, the look check captures those states and the plan records
each as present or absent with its screenshot path, so a missing state shows at its slice, not at the
end.

## The brief (checked by `scripts/ui-brief-check`)

Any brief that creates or changes a screen, widget, chart or page is a UI brief. Write it to a
file and run `ui-brief-check <brief.md>` before delegating; it exits 1 until the brief has:

```
## UI inheritance
| Source | Path or SHA | Take from it |
|---|---|---|
| Mock-up (signed off) | mockups/…/x-v22.html | layout, copy, order, sizes |
| Original screen | lib/…/alarm.dart @ <sha> | toggles, rows, buttons, theme |
| Prior pilot / landed feature | pilot/day-timeline @ c6b764aae | annotations, list, day row |

## Fidelity check
Screenshot pairs (mock-up | build), same viewport, one per mock-up state: <dir>
Allowed runtime environments: <named emulators or devices>
```

- **Mock-up:** the signed-off version, never an earlier one. Read its CSS for sizes and colours.
- **Original screen:** the screen this replaces or extends, at the base SHA.
- **Prior pilots and landed features:** search for them; don't rely on memory. `git branch -a
  | grep -i pilot`, and `git log --all -i --grep=<feature>` for each control the mock-up shows
  (chart, toggle, list row, editor). Name each one, or write `none found: <what you searched>`.
- **Take from it:** the concrete widgets, painters or styles to reuse.

Require a running build screenshot from an emulator or device for every
mock-up state. Name the permitted environments in the brief. A Boat
emulator is separate from the owner's device and may be listed when the
owner reserves installation on their own device.

## Implementer duties

1. Before writing UI code, list in the report which widget or painter from each source it will
   reuse. If it won't reuse one, it says why.
2. Never theme around the app: no local `ThemeData`/colour-scheme overrides that change how shared
   controls draw.
3. Before handing back, it takes screenshots of the mock-up and the build at the same viewport,
   puts each pair side by side, and lists every visible difference. That covers layout, order,
   controls, copy, colours, chart marks, and the default state on open. Fix the differences or
   list them as deferred.
4. If the mock-up can't be rendered (no browser), say so, and compare against its CSS and markup
   line by line.

## Gate before the owner sees it

A UI handoff (screenshots, iteration build, APK) is blocked until a fidelity pass has run. A
reviewer from the allowed list (SKILL.md §2), not the author's model, and never Sol, which lacks UX
judgement (`quirks-sol.md`), compares the screenshot pairs against the mock-up and the inheritance
table, and writes `fidelity-review.md` (owner, 2026-11-28). Neon writes nothing, so it answers in
chat and the orchestrator saves the file. It ranks differences by how much the owner
would notice. Fix the top ones before the owner looks. The orchestrator compares at least one pair
itself, and never forwards screenshots it hasn't compared.

Screenshots show looks, not behaviour. A build also waits for the real-path coverage list
(`phases.md` §5): each added interaction named with the autonomous test that runs it on its
shipped path, passing on that exact build (owner, 2026-12-03, after a pilot APK crashed on its
first sideways drag).

## Sol UI harness (trial, owner 2026-12-02)

Sol gets technical details right and loses the mock-up's direction. Its review-automata renderer
matched 1 of 20 v1.23 states after many owner rounds, and it once copied the mock-up byte for byte.
Without this harness, "looks good, build it" does not work with Sol. These five parts make it work;
use all five for any UI build Sol implements (and they help any model):

1. **Detail ledger.** Before a UI slice starts, extract every state, piece of copy, landmark style
   and interaction from the signed-off mock-up by program (drive its states, read computed styles
   and `innerText`), one row each, into the T3 work queue. A brief's slices are built from ledger rows.
2. **Look gate.** Each acceptance drive also runs on the mock-up in the same browser. At each state
   compare computed font, colour, background, border, radius, padding, gap, shadow, position and rect
   for the landmarks, diagram node boxes and edge dash patterns, and the `innerText`. Colours and
   enums exact, lengths ±1px, rects ±2px. One `intended-deltas.json` lists every allowed difference
   with its source; nothing else may differ. This gate lives in red.
3. **No byte copy.** A metamorphic test varies the data (reorder, rename, add an item) and asserts the
   page follows. A copied or fixture-bundled page fails it.
4. **Rows per slice.** Each slice names its ledger rows and hands back a screenshot pair per row.
5. **No open rows.** The implementer cannot hand back while any row is neither done (with its pair)
   nor deferred with the orchestrator's agreement.

A non-Sol reviewer still runs the fidelity pass (above). Trial and its bar: Sol, given only "build
mock-up X" plus the harness, passes the look gate and the fidelity pass finds at most 3 glance-level
differences within 2 fix rounds. First trial: review-automata app slice 06 (Sol) against slice 07
(Sonnet), judged blind by Neon; results in `mstack.research/unified-fields/runs/sol-ui-trial/`.
