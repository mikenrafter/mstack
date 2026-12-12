# Current-screen goldens before mock-up drafting

When a mock-up adjusts existing UI, the orchestrator must actually view goldens
of that screen and its relevant states from the build the owner currently uses
before the first mock-up write. Listing paths or reading source is insufficient.

Check that each golden represents that build and state. Record the image path,
screen/state, build identity such as version and commit where available, capture
date, device/viewport, and how it was established as the currently used build in
the feature journey or mock-up notes. Keep unknown identity fields explicit.

An old pilot or earlier mock-up can inform reuse but cannot substitute for the
current screen. If goldens are missing, stale, or cannot be tied to the currently
used build, capture and view the actual current screen first. If that build is
unavailable, report the missing evidence and pause that mock-up's drafting;
continue independent authorized work.

This is a pre-draft reference check. Existing mock-up sign-off, implementation
inheritance and later fidelity checks still apply. A wholly new screen has no
existing-screen golden to examine.
