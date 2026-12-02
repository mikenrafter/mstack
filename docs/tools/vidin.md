# vidin

[vidin](https://github.com/teunlao/vidin) is a command-line tool by [teunlao](https://github.com/teunlao), not mine. It reads a screen recording, finds the moments where the screen changed, and writes out timestamped frames, contact sheets and a short report. I use it to read recordings of bugs.

## What it replaces

A recording of a bug is slow to scrub by hand, and thumbnails at a fixed interval can miss the moment that matters. vidin picks the frames where pixels changed and gives each a timestamp, so I open two or three full frames instead of dozens.

## How the build loop uses it

1. The agent copies the clip into the project's research directory and uses a fresh output folder for each clip, because the frames and manifest keep whatever the recording showed, including the source path.
2. `vidin probe <clip>` gives length and size. Then `vidin <clip> -o <dir>` runs with the `bug-report` profile. `walkthrough` suits long tours and `dense` suits brief changes. `vidin zoom` samples a short window at a higher frame rate.
3. It reads the report and one contact sheet first, then opens only the frames it needs, quoting any on-screen text with its timestamp. The original clip stays the evidence. The frames are a map.
4. To brief another model, it writes the time, the expected state, the observed state, the frame paths and the region, and it transcribes important text rather than trusting the model to read it from a frame.

vidin runs ffmpeg locally. In my read of its code, an ordinary local file triggers no upload and no model call. The installed wrapper switches URL input off.

## Limits and status

It is installed, and its first real use is its trial. Each use gets a log entry: what I was looking for, whether vidin found it, the timestamp error, the frames I opened and what it missed or invented. After about five uses, I compare it with plain ffmpeg frames and decide whether to keep it.

My assessment so far is a read of the source and the npm metadata. Its behavior, speed and gain are untested.

- It finds where pixels changed. It does not judge whether a screen looks right. Screenshot pairs and the fidelity reviewer still decide that.
- A flash that ends before the screen settles can be missed, even in dense mode. A "quiet stretch" in the report is not proof that nothing moved.
- Frames are resampled WebP, so they are never pixel golden images. Frame tests use lossless captures and a controlled clock.
- Any frame an agent opens goes to its model provider like any other image.

## Where it lives

**[The vidin skill](../../skills/vidin/SKILL.md)** holds the commands and the trial rules.
