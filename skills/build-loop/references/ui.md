# build-loop reference: UI work (briefs, inheritance, fidelity)

Source: edge alarms/timelines pilot (owner, 2026-11-19, m233). The implementer rebuilt controls;
the owner spotted it in screenshots.

## The rule

UI work inherits before it builds. The brief names every inherited source; the implementer reuses
its code. New code only covers mock-up additions.

## Who makes the mock-up

Before drafting existing-UI mock-ups, read [current-screen goldens](current-screen.md) in full for viewing and recording the currently used build.

The orchestrator, always (owner, 2026-11-21). It writes and revises every version itself, shows it
through the mock-up kit (below) and gets explicit owner sign-off before implementation.

**Showing a mock-up (owner, 2026-12-02).** Every mock-up, real build or other HTML page the owner
asks for goes through the mock-up kit (mstack `tools/mockup-host`, installed by agent-integration as
`mockup-host-mcp`): one self-contained HTML file per version under the project's research
directory, opened with `open_mockup {path, title, version, halfway}`. Leave `halfway` at `auto` (a notice only on pages at least four screens tall), or set `off` for short or quickly iterated mock-ups and `on` for long reviews. The owner taps **Open** for the full
screen and **Feedback** to leave numbered notes, which arrive as model context. Link the HTML
file by absolute path in the reply. Test: the reply carries an Open launcher from `open_mockup`.

**Inline demo is the default (owner, 2026-12-08).** A mock-up fills the viewport with the app
screen: no surrounding heading, prose or phone frame. Mock-up-only controls (layout variants, state
switches, alternative defaults) are app-style cards in its scroll flow, usually at the end. Commentary
goes only in the reply. For requested side-by-side variants, keep one inline demo with an internal
variant switch. Prefer scrolling to controls; pinning them impairs the app experience. Fix a control
only if a configuration otherwise leaves it unreachable, such as a full-screen state without an
exit (owner, 2026-12-09). Test: the first screen shows only the app, without outside text; every demo
state can be left without a fixed control.

Show the version without asking for sign-off. Ask for sign-off only if the owner
has neither left a mock-up comment nor sent a message about that version, and at
least five minutes have passed since you showed it. Keep already approved
independent work moving. Silence and feedback without explicit sign-off leave
the implementation gate in place.

Every page for T3 leaves about 6rem below its last card for the mobile navigation. Never put a mock-up step in an implementer or
reviewer brief; implementers needing design changes ask the orchestrator.

**Neon reads each mock-up round, alongside the owner (owner, 2026-11-21; parallel since 2026-11-26).**
Neon (Gemini Neon, `delegate_task`) writes legibly; reading it improves the orchestrator's owner notes.
Neon and the owner catch different things; neither waits: show each version as soon as it renders;
in the same turn send Neon its HTML path and your note. Neon writes and edits nothing.
It returns:

1. what a first-time reader sees first, second and third, and what they will miss;
2. labels, copy or groupings it found unclear, each with a rewrite;
3. its own version of the note to the owner.

Read Neon's full answer alongside owner feedback; incorporate both into the next version yourself.
Neon's note is input, not the message. With the next version, briefly tell the owner which Neon
points you took or left. The pass is advisory and runs alongside the Claude agent cap. Skip it, and say so in the note, when vigil advice shows the Antigravity
budget past 90%. If Neon has not answered within about 10 minutes, carry on without it. Neon does
not write mock-ups (rule above), and its brief carries the Neon brief lines in `quirks-neon.md`.

**Notes that arrive mid-review go on a next-version list (owner, 2026-12-02 retro).** Number every
owner note and Neon point arriving while a version is out. Show the list with the next version:
done, changed, or not taken and why. Batch notes per version; list even those deferred further.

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
  Read `ui-signoff.md` for which mock-up details a sign-off binds.
- **Original screen:** the screen this replaces or extends, at the base SHA.
- **Prior pilots and landed features:** search for them. `git branch -a
  | grep -i pilot`, and `git log --all -i --grep=<feature>` for each control the mock-up shows
  (chart, toggle, list row, editor). Name each one, or write `none found: <what you searched>`.
- **Take from it:** the concrete widgets, painters or styles to reuse.

Require a running build screenshot from an emulator or device for every
mock-up state. Name the permitted environments in the brief. A Boat
emulator may be listed when the owner reserves installation for their own device.

## Implementer duties

1. Before UI code, report each source's widget or painter to reuse, or explain non-reuse.
2. Never theme around the app: no local `ThemeData`/colour-scheme overrides that change how shared
   controls draw.
3. Before handoff, take mock-up/build screenshots at the same viewport, pair them side by side
   and list every visible difference. That covers layout, order,
   controls, copy, colours, chart marks, and the default state on open. Fix the differences or
   list them as deferred.
4. If the mock-up can't render, say so and compare its CSS and markup line by line.

## Gate before the owner sees it

A UI handoff (screenshots, iteration build, APK) is blocked until a fidelity pass has run. A
reviewer from the allowed list (SKILL.md §2), not the author's model, and never Sol, which lacks UX
judgement (`quirks-sol.md`), compares the screenshot pairs against the mock-up and the inheritance
table, and writes `fidelity-review.md` (owner, 2026-11-28). Neon answers in chat and the
orchestrator saves the file. It ranks differences by how much the owner
would notice. Fix the top ones before the owner looks. The orchestrator compares at least one pair
itself, and never forwards screenshots it hasn't compared.

Read [Components first](fidelity-components.md) in full before any fidelity review.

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
