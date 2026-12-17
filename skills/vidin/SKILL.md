---
name: vidin
metadata:
  emoji: "🎞️"
description: "Use when a screen recording or video has to be read: the owner's bug recordings, a transition or animation to check, or footage too long to scrub by hand. Not for still screenshots or for judging whether a screen matches its mock-up."
---

# vidin: read a recording as keyframes

`vidin` (teunlao/vidin 0.1.1, installed by agent-integration) finds the moments in a recording where
the screen changed and writes them out as timestamped frames, contact sheets and a short report. It
runs ffmpeg locally and makes no network or model calls; URL input is switched off in the installed
wrapper, so give it local files only. Assessment: `mstack.research/vidin/report.md`.

## Status: installed, not yet proven (owner, 2026-12-02)

The first real use is the trial. Each use appends one entry to `mstack.research/vidin/uses.md`:
the date, the clip (kind and length, never private content), what you were looking for, whether vidin
found it, the timestamp error against the source, frames opened, time spent, and anything it missed or
invented. After about five uses, compare with plain ffmpeg frames and tell the owner whether to keep it.

## Use

1. Work on a local copy under the project's research directory, in a fresh output folder per clip.
   A recording can show private data, and the frames and manifest keep it (including the source path).
   Anything you open goes to the model provider like any other image.
2. `vidin probe <clip>` for length and size. Then `vidin <clip> -o <dir>` (profile `bug-report`;
   `-p walkthrough` for long tours, `-p dense` for brief changes). For a short window,
   `vidin zoom <clip> --from MM:SS --to MM:SS --fps 4`.
3. Read `REPORT.md` and one contact sheet first. Open only the two or three full frames you need, and
   quote any on-screen text with its timestamp. The original clip stays the evidence; frames are a map.
4. Run `vidin --help` for the exact flags of the installed version before scripting them.

## Limits

- It finds where pixels changed. It doesn't judge whether a screen looks right: screenshot pairs and
  the fidelity reviewer still decide (build-loop `references/ui.md`). Never ask Sol to judge a look
  from vidin frames (`references/quirks-sol.md`).
- Frames are resampled WebP: never pixel goldens. Hardening frame tests use lossless captures with a
  controlled clock.
- A flash that ends before the screen settles can be missed, even in dense mode. "Quiet stretch" in the
  report isn't proof that nothing moved.

## Briefing another model with it

Give a short text brief: the time, the expected state, the observed state, the frame paths and the
region. Transcribe important text rather than relying on the model to read it from a frame.
