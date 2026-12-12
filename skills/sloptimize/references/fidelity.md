# Fidelity insurance

## Source

[Aaryan1524/Visualize](https://github.com/Aaryan1524/Visualize), checked
2026-12-12, describes its output as "signed off by two independent fresh-context
reviewers." The owner's practice-watch recommendation identifies the split as a
Concept Auditor reading model/config code without screenshots, and a Visual
Director reading rendered PNGs without code. Its artifact seal binds approvals
to exact HTML and the headless Chrome stamp using SHA-256.

For this optimization workflow, adapt that seal to the baseline and candidate
commit SHAs, reviewed code and exact screenshot bytes. The two reviews check
different evidence; neither reviewer may have authored the candidate.

## Disjoint reviews

For visual workloads, start two fresh contexts for each candidate. Nonvisual
workloads mark visual review not applicable with a reason and retain a fresh
Concept Auditor review. The Visual Director receives only
paired baseline and candidate PNGs and, for animated output, videos captured
with identical RNG seeds and frame timestamps. The Visual Director loads the
`vidin` skill to review the videos alongside the stills. Exclude source code, briefs, implementer
notes, timings and the other reviewer's findings. Ask for visible regressions
with image coordinates and a verdict. Include sampled motion and interaction
states in the capture pairs.

The Concept Auditor receives only baseline/candidate code and the diff,
including model/config changes. Exclude all images and the other reviewer's
findings. Ask whether behavior and semantics remain equivalent, with concrete
code findings and a verdict.

The orchestrator prepares a sealed manifest with baseline and candidate commit
SHAs, the frozen contract SHA-256, and SHA-256 hashes of every reviewed code
artifact, PNG and video. Each verdict
records its applicable artifact hashes and commit SHAs. Keep the PNG hashes
available as opaque identifiers to the Concept Auditor without image access,
and code hashes as opaque identifiers to the Visual Director without code
access. Both verdicts reference the same SHA-256 manifest hash.

Before acceptance, the orchestrator recomputes all hashes and requires all
applicable approvals for that exact manifest: both reviewers for visual
workloads, Concept Auditor alone when visual review is not applicable. Any
changed code or capture invalidates the approvals. Repair, recapture where
applicable, remeasure and repeat the applicable fresh reviews.
Unresolved regressions or disagreements block acceptance.

Review Neon's exploration and any distinct Sol-distilled commit separately.
Approval binds an exact commit SHA and never transfers to rewritten code; an
unchanged exploration commit accepted verbatim needs no duplicate review. Keep deterministic image comparisons alongside
the reviewers, with rendering tolerances fixed before experimentation. Preserve
captures, difference images, sealed manifests, verdicts and resolutions with
the journey. Agreement alone cannot replace correctness checks.
