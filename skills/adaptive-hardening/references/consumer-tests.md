# Consumer tests

At existing periodic maintenance or hardening, inspect real consumers for gaps
in supported usage. Reuse the project's completion history and audit allowance;
record the scan revision/date, sources and next eligible maintenance review.
Do not create another scheduler or scan every ordinary change. If no scan fits
the allowance, record the deferral in the existing follow-up ledger.

1. Find a bounded sample of consumers through known integrations, dependency
   references or code search. Record repository URLs, exact revisions and the
   interfaces exercised. An unavailable search leaves coverage unknown.
2. Compare their usage against our documented contract and existing tests.
   Select a fixture only when it exercises relevant, supported behavior missing
   from our suite. A consumer's unsupported invocation does not change our contract.
3. Check permission/license compatibility before copying. Attribute the source
   repository, revision, original fixture path and license; record adaptations
   and remove private data. Label it `consumer test` in the suite's normal
   metadata or test documentation. If copying is unsuitable, construct an
   independently authored case from the supported contract and cite the lead.
4. Exercise the real public entry point. State the supported behavior and fault
   it catches using `test-quality`. Compare old/new revisions on identical
   pinned fixtures when checking a proposed compatibility change. Both results
   belong in the evidence; an unavailable baseline remains unknown.
5. Record adopted cases and rejected candidates with reasons. No consumers,
   already-covered usage, incompatible use or unsuitable fixture licensing can
   correctly yield no new fixture. Do not add irrelevant tests to fill a quota.

Acceptance exercise: a real consumer exposes a supported usage gap; the adopted
case has provenance, a consumer-test label and a meaningful failure on the
broken behavior. A second consumer uses an unsupported interface or duplicates
coverage; preserve the no-fixture decision without expanding the contract.

## Source and adaptation

[Crater](https://github.com/rust-lang/crater), checked 2026-12-12, runs build/test
experiments over crates across Rust toolchains. It is a compiler-ecosystem test
tool. Our adaptation is a periodic, selective consumer review and local fixture
practice. It does not imply installing Crater or running an ecosystem-wide sweep.
