# Dispatch form
Use this form for every implementer and reviewer brief. Run `brief-check BRIEF.md` (installed on PATH)
before dispatch. It checks the header, not whether the promised dialogue happens.
Read `dialogue.md` fully for exchanges, evidence and ledger recording.
Read `scoping.md` fully for the thirty-minute flag and phase boundaries.

Place one JSON object in a fenced `json` block beneath `## Dispatch`, before
`## Task`. Copy the policy values below unchanged; fill the focus with this run's
behavior, invariants, priorities and evidence. Empty focus arrays fail, except
`priority_concerns` and `lower_priority`, which may be empty.

```json
{
  "boldness": "Remember that you are motherfucking powerful. You need to go full gas, balls to the wall. Get this crazy shit done. Be ambitious. Be courteous with the user, but when they ask you to be bold, be very bold, and even when they don't ask, be bold.",
  "thirty_minute_flag": "After 30 minutes on one problem across 3 or more runs, flag it to the orchestrator and continue the rest.",
  "vigil": "Never use vigil orchestrator mode (orchestrator: true / --orchestrator).",
  "five_minute_read": "About five minutes in, the orchestrator reads 1-5 relevant files and asks 2-3 work-grounded questions; short batches do this at handoff.",
  "hourly_steering": "The orchestrator steers each running subagent at least hourly after reading 1-5 files or commits.",
  "reply_route": "Messages come from the orchestrator, not the owner. Answer in plain chat text, never with owner-facing tools.",
  "round_focus": {
    "most_important": ["Replace with the behavior this run must deliver."],
    "invariants": ["Replace with a contract this run must preserve."],
    "priority_concerns": [],
    "lower_priority": [],
    "evidence": ["Replace with available evidence or explicitly name what is unknown."]
  }
}
```

Every message opens with `[from: orchestrator (<model>, thread <id>) · to: <role> · not the owner]`.
Implementers begin immediately without proposal approval. Each reviewer round
needs one substantive exchange with the orchestrator, two with Fable. A clean
approval counts as no exchange. Record focus and dialogue in the ledger;
serious defects remain in scope regardless of priority.

The thirty-minute flag covers the same test or symptom over three or more
runs. The orchestrator defers it to hardening or asks the owner. Boldness
never changes the agent cap or skips verification, scope control or approval.
UI briefs also pass `scripts/ui-brief-check`.

## Trial measurement
Keep ten real briefs immediately before adoption and the next ten dispatched
with this form in project research. Run the checker on each saved header and
record missing clauses per brief, total omissions, role and source locator.
A legacy free-text brief failing this parser means unstructured, not proof
that its prose omitted every clause. Audit its six clauses manually as the
baseline. Keep fixture tests separate from this prospective measurement;
report an incomplete sample as pending, never as an improvement.
