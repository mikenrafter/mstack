# Look check

The look check is how the build loop confirms that a built screen matches the mock-up I signed off. It compares screenshot pairs, mock-up and build, at the same viewport, one pair for each state the mock-up shows.

## What it replaces

In one pilot the implementer had the signed-off mock-ups but rebuilt toggles, list rows, chart annotations and a chart from scratch. The app and two earlier pilots already did all of those correctly. I caught it from screenshots. The check moves that catch ahead of me.

## How the build loop uses it

1. The orchestrator writes each mock-up version itself and shows it to me.
2. After sign-off, the orchestrator writes the implementer's brief with a `## UI inheritance` table. It names the signed-off mock-up, the original screen and every earlier pilot or landed feature the screen reuses, each by path or commit, plus what to take from each. Where there is no prior feature, the row says `none found:` and what was searched.
3. The brief also has a `## Fidelity check` section that asks for screenshot pairs and names the emulators or devices that may produce them.
4. `ui-brief-check <brief.md>` exits 1 until the table has all three rows, each with a path, a commit or `none found` and a "take from it" cell, and until the check section asks for screenshots. The brief is not sent before it passes.
5. The implementer lists what it will reuse from each source before writing UI code, and does not override the app's theme.
6. Before handing back, the implementer takes the pairs, lists every visible difference in layout, order, controls, copy, colors and default state, and fixes or defers each.
7. A reviewer who did not write the code compares the pairs with the mock-up and the table, and writes `fidelity-review.md` with differences ranked by how much I would notice. The orchestrator compares at least one pair itself. I see the build after the top differences are fixed.

## Limits and status

`ui-brief-check` checks the brief's structure with pattern matching. It cannot tell whether the named sources are right, and it does not look at a screenshot. The comparison itself is done by a model reviewer and the orchestrator, so it can miss a difference.

A stricter harness is on trial for a model that tends to lose the mock-up's direction. It compares computed styles and text between mock-up and build, and lists every allowed difference. Its pass bar is in the UI reference.

The check needs a running build and a way to capture screenshots. The brief names the allowed emulators or devices, which can be a Boat emulator.

## Where it lives

The rules are in *[the UI reference](../../skills/build-loop/references/ui.md)*. The script is [ui-brief-check](../../skills/build-loop/scripts/ui-brief-check).
