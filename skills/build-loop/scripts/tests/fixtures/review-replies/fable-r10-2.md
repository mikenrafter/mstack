# Layer 10, closing round — Fable review

Reviewed detached `918b1aec`: the answer `810efeeb..918b1aec` in full, the layer `b03354ba..918b1aec` where ...

Paths are relative to the repository unless they begin with `/`.

## Findings

S40 [should] [needed for bar: yes] scripts/mic-proof:416 the row `recovers` passes with F2's answer taken out, because Android's recorder makes itself anew after `killall audioserver` and the source never ends

History: the row presses Home, kills `audioserver`, and passes when two more records arrive and the state is ...

That matters because the three lines in `TrackService.inputOf` are the whole wiring of F2, no JVM test ...

Two smaller holes in the same row. The state is read once, at the moment the records appear, and everything ...

Smallest fix: judge the row by its journal, which it already collects. Require the line `Track 1 failed` ...

S41 [nit] [needed for bar: no] scripts/mic-proof:397 `silenced` counts slabs and calls them openings

History: F6.3 asked the row to count the openings, so that "in one opening" is proven. The row counts `opens ...

S42 [nit] [needed for bar: no] track-mic/src/main/kotlin/app/reverb/sources/FrameTimes.kt:53 "The sample clock is never quite as fast as ours" says it is always slower, and "moved a little with each read" holds for a slow clock only

History: the sentence means "never exactly as fast"; `MicSourceTest.withoutATimeTwoClocksStayTogether` runs ...

## Is each closed

- **F1** closed. `MicSource.kt:60` reads again after every rest that ended early; ...
- **F2** closed in the code, unproved by its row: S40. The walk is below.
- **F3** closed as proposed (`SourceShell.kt:284`), and the test now runs a first record of every kind.
- **F4** closed: `MicSource.kt:117` and the test's "why" say what the early read is for.
- **F5** closed: the choice is in the KDoc and pinned by `aJumpWithoutALossMovesTheReadThatFindsIt`.
- **F6** 1, 2, 4, 5 closed (one pid, `Grant`, `Fatal signal` and asked in `tone` and `background`, the ...
- **F7** closed: the claim cites the probe and a test of the source, not of the fake alone.
- **F8** closed (`SoundSink.kt:26`). **F9** closed (`Silencing.started`, and a word from before the start ...
- **F10** 1, 3, 4, 5, 6 closed. 10.2 declined; I agree it loses nothing.
- **T1** closed by `kept`; **T2** by the two conditions in `handInTheRest` and `isGoingOn` in the ordinary ...

## F2 through `tellEnd`, `finish`, `stopSelf` and the next `Open`

A source returns `Failed` with the screen off. `recorder.ended` answers inside the call, after the last sound ...

Android's side, from reading AOSP `android15-release` `ActiveServices.java`, not from a device: `stopSelf` ...

The histories I tried against it and found holding: a close between the source's end and the worker's task ...

What it does not cover, and says or implies: a retry that comes later than 5 s; an end that Capture does not ...

One thing about the history itself, which S40 rests on: after a plain death of the audio service the recorder ...

## `FrameTimes`

It is as simple as the job allows: one mapping for what comes, a short queue of older mappings with the frame ...

## The two new classes

`CodecProcess` sits right. Admission and ownership are where the one encoder is, the recorder's lock is ...

`CrashWindow.kt` sits right: the rule, its record and its window are together beside `SoundCodec`, and what ...

## `scripts/mic-proof`

Beyond S40 and S41 I found no row that passes what it claims to exclude. T4's fixture and its counterpart at ...

## Validation and evidence

- Read in full: the spec, both earlier reviews, `FrameTimes`, `MicSource`, `Microphone`, `Silencing`, ...
- `python3 -m unittest test_mic_proof` in `scripts/`: 8 tests, OK.
- AOSP `android15-release` `AudioRecord.cpp` and `ActiveServices.java` fetched and read for S40 and the F2 ...
- One Gradle run of the two allowed, started at 00:57 UTC as asked: `gradle :track-mic:testDebugUnitTest ...
- Before the run I put `opus.aar` from this worktree into the run's remote checkout, as both earlier reviews ...
- Not run by me: the other module checks, `tq`, anything on a device.
- S40 has no run: it needs a device. S41 and S42 are from reading; each names its lines.

VERDICT: CHANGES

SCORE[legibility]: 8/10 (say of the sample clock what is so, and drop the bound that decides nothing: S42)
SCORE[error-paths]: 8/10 (show on a device that a source's own end keeps the foreground; say what follows a retry that finds no audio service)
SCORE[concurrency]: 8/10 (give up a source that never returns after the service has ended, so that its codec does not stay the owner of the process)
SCORE[durability]: 8/10 (stall our own source on a device for 25 s, and run the layer on a phone)
SCORE[architecture]: 9/10 (the boundaries and the two new classes are right; nothing to move)
SCORE[security]: 9/10 (nothing new is exposed; run the grant and the peer check on Android 12 and 13)
SCORE[testability]: 7/10 (make `recovers` fail when the source never ended, and judge it by a settled state: S40; count openings or drop the count: S41)
SCORE[structure]: 8/10 (`FrameTimes`, `CodecProcess` and `CrashWindow` each hold one thing; name the 3 of the ready queue)
