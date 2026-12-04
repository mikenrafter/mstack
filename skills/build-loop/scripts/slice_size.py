#!/usr/bin/env python3
"""Record, check and tune the build-loop trial slice band.

Run record beside the checkout's slices/ directory, or pass --root to use a
research copy. Supply the review-ledger path for that slice with --ledger
(default: NN.ledger.json next to NN.jsonl). The ledger may be created later.
Slices reviewed together share one ledger, and each takes its round count.

Check allows up to the method band across modules, and more only inside one module.
A green-only slice (pilot, owner 2026-12-04) adds no tests and skips the test band; with
--feature, check also rejects it when the feature already has a green-only slice.

Tune searches the given folders for slices/**/*.jsonl. The latest record in
each log supplies the sizes. Each slice with rounds contributes once per
distinct model version, across roles and complexity kinds. The proposed
bounds cover the slices at or below that version's median round count.
"""

import argparse
from collections import defaultdict
import fcntl
import json
import os
from pathlib import Path
import re
from statistics import median
import sys


KINDS = ("state", "concurrency", "parsing", "ui", "io", "other")
MODEL_ROLES = ("red", "green", "reviewer")
BAND = {"normal": (3, 8), "hidden": (2, 4), "methods": (2, 5)}
# Up to BAND["methods"] may span modules; a slice inside one module may go up to this (owner, 2026-12-04).
ONE_MODULE_METHODS = 10


def counts(slice_record):
    return {field: slice_record[field] for field in BAND} | {"modules": len(slice_record["modules"])}


def earlier_green_only(root, feature, number):
    for path in sorted((root / "slices" / feature).glob("*.jsonl")):
        event = latest_record(path)
        if event and event.get("green_only") and event.get("slice") != number:
            return event.get("slice")
    return None


def check(args):
    sizes = counts(vars(args))
    low, high = BAND["methods"]
    one_module = sizes["modules"] <= 1
    faults = []
    if args.green_only:
        if sizes["normal"] or sizes["hidden"]:
            faults.append(f"green-only slice adds {sizes['normal']} normal and {sizes['hidden']} hidden tests (expected none)")
        if args.feature:
            prior = earlier_green_only(args.root, args.feature, args.slice)
            if prior is not None:
                faults.append(f"green-only slice: {args.feature} already has one (slice {prior}); the pilot allows one per feature")
    for field, (low_f, high_f) in BAND.items():
        if args.green_only and field != "methods":
            continue
        value = sizes[field]
        if field == "methods":
            high_f = ONE_MODULE_METHODS if one_module else high
        # tq-mutant M-701 boundary assumes=A-701 killed-by=test_check_accepts_both_inclusive_edges
        # | if low_f < value <= high_f:
        if low_f <= value <= high_f:
            continue
        if field != "methods":
            faults.append(f"{field} tests: {value} (expected {low_f}–{high_f})")
        elif one_module:
            faults.append(f"methods: {value} in one module (expected {low}–{ONE_MODULE_METHODS})")
        else:
            faults.append(f"methods: {value} across {sizes['modules']} modules "
                          f"(expected {low}–{high}; up to {ONE_MODULE_METHODS} in one module)")
    for fault in faults:
        print(fault)
    return int(bool(faults))


def append_event(path, event):
    # Match Test Quest's append_gate locking and JSONL framing.
    line = json.dumps(event, sort_keys=True, separators=(",", ":"), allow_nan=False) + "\n"
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a+b") as stream:
        fcntl.flock(stream, fcntl.LOCK_EX)
        if stream.seek(0, os.SEEK_END):
            stream.seek(-1, os.SEEK_END)
            if stream.read(1) != b"\n":
                line = "\n" + line
        stream.write(line.encode("utf-8"))
        stream.flush()
        os.fsync(stream.fileno())


def record(args):
    if args.slice < 1 or not re.fullmatch(r"[A-Za-z0-9_][A-Za-z0-9_.-]*", args.feature):
        raise ValueError("use a positive slice number and a feature name without path separators")
    if any(getattr(args, field) < 0 for field in BAND):
        raise ValueError("slice counts must be nonnegative")
    path = args.root / "slices" / args.feature / f"{args.slice:02d}.jsonl"
    entry = {field: getattr(args, field) for field in (*BAND, "feature", "slice", "modules", "kind")}
    entry.update({f"{role}_model": getattr(args, f"{role}_model") for role in MODEL_ROLES})
    if args.green_only:
        entry["green_only"] = True
    if args.ledger is not None:
        entry["ledger"] = os.path.relpath(args.ledger.resolve(), path.parent.resolve())
    append_event(path, {"event": "slice-size", **entry})


def latest_record(path):
    latest = None
    with path.open(encoding="utf-8") as stream:
        fcntl.flock(stream, fcntl.LOCK_SH)
        for number, line in enumerate(stream, 1):
            if not line.strip():
                continue
            try:
                event = json.loads(line)
            except ValueError as error:
                raise ValueError(f"{path}:{number}: {error}") from error
            if isinstance(event, dict) and event.get("event") == "slice-size":
                latest = event
    return latest


def round_count(path):
    try:
        ledger = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return 0
    except ValueError as error:
        raise ValueError(f"{path}: {error}") from error
    if not isinstance(ledger, dict) or not isinstance(ledger.get("rounds"), list):
        raise ValueError(f"{path}: expected a Review Ledger with a rounds list")
    return len(ledger["rounds"])


def tune(args):
    groups = defaultdict(list)
    paths = set()
    for root in args.folders:
        if not root.is_dir():
            raise ValueError(f"{root}: expected a research directory")
        paths.update(path.resolve() for path in root.glob("**/slices/**/*.jsonl") if path.stem.isdecimal())
    pending = 0
    for path in sorted(paths):
        entry = latest_record(path)
        if entry is None:
            continue
        ledger = (path.parent / entry.get("ledger", path.with_suffix(".ledger.json").name)).resolve()
        rounds = round_count(ledger)
        if not rounds:
            pending += 1
            continue
        for version in {entry[f"{role}_model"] for role in MODEL_ROLES}:
            groups[version].append((rounds, counts(entry)))

    if pending:
        print(f"{pending} {'slice' if pending == 1 else 'slices'} without review rounds", file=sys.stderr)
    if not groups:
        print("No reviewed slices to tune.")
    for version, samples in sorted(groups.items()):
        cutoff = median(rounds for rounds, _ in samples)
        selected = [sizes for rounds, sizes in samples if rounds <= cutoff]
        proposal = []
        for field in ("normal", "hidden"):
            values = [sizes[field] for sizes in selected]
            proposal.append(f"{field} {min(values)}–{max(values)}")
        for label, wanted in (("methods across modules", True), ("in one module", False)):
            values = [sizes["methods"] for sizes in selected if (sizes["modules"] > 1) == wanted]
            proposal.append(f"{label} {min(values)}–{max(values)}" if values else f"{label} none")
        print(f"{version} (n={len(samples)}, proposed from {len(selected)}): {', '.join(proposal)}")


def nonblank(value):
    value = value.strip()
    if not value:
        raise argparse.ArgumentTypeError("expected a nonblank name")
    return value


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(required=True)
    writer = sub.add_parser("record", help="append a slice-size event")
    writer.set_defaults(run=record)
    writer.add_argument("--root", type=Path, default=Path("."), help="directory containing slices/ (default: cwd)")
    writer.add_argument("--feature", required=True)
    writer.add_argument("--slice", type=int, required=True)
    writer.add_argument("--kind", choices=KINDS, required=True)
    writer.add_argument("--ledger", type=Path, help="path to this slice's Review Ledger")
    for role in MODEL_ROLES:
        writer.add_argument(f"--{role}-model", type=nonblank, required=True)
    planner = sub.add_parser("check", help="report every field outside the trial band")
    planner.set_defaults(run=check)
    for command in (writer, planner):
        for field in BAND:
            command.add_argument(f"--{field}", type=int, required=True)
        command.add_argument("--module", dest="modules", type=nonblank, action="append", default=[],
                             help="name of a touched module (repeat for multiple modules)")
        command.add_argument("--green-only", action="store_true",
                             help="a green-only slice: no red, edits existing tests only (pilot)")
    planner.add_argument("--root", type=Path, default=Path("."), help="directory containing slices/ (default: cwd)")
    planner.add_argument("--feature", help="check the one-green-only-slice cap against this feature's log")
    planner.add_argument("--slice", type=int, help="this slice's number, so its own record does not count")
    tuner = sub.add_parser("tune", help="propose a band per model version from reviewed slices")
    tuner.add_argument("folders", type=Path, nargs="+", help="research folders to scan recursively")
    tuner.set_defaults(run=tune)
    args = parser.parse_args()
    try:
        return args.run(args)
    except (OSError, ValueError) as error:
        parser.exit(2, f"slice-size: {error}\n")


if __name__ == "__main__":
    sys.exit(main())
