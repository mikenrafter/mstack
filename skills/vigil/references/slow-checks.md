# Checks that run too long

Checks finish within 10 minutes (owner, 2027-01-01). A keepalive also watches
every qex job its session started, even one you never added to a hold (found
by process ancestry, or a `session:ID` qex tag). It wakes you once with:

- `slow_check`: the job passed its `expect_s` or P80, or 10 minutes without one.
- `unexpected_cpu`: its CPU time passed 2 x estimate x claimed cores.
- `host_overload`: the 5-minute load passed 120% of cores while your work runs
  (10-minute cool-down). Move heavy work to Boat.

Treat each as a question, not a wait. Your next message names the cause and a
fix that keeps every check the slow run enforced (narrower selection,
parallel runs, caching, one combined compile), or says why the suite really
is that large and how often it should run. `hold estimate` refuses a longer
estimate without a cause and keeps the cause in the item ledger.
