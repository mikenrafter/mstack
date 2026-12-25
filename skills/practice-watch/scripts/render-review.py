#!/usr/bin/env python3
"""Render canonical review cards, reconciling saved fields from every version."""

import argparse
from copy import deepcopy
from datetime import datetime, timezone
from glob import glob
from html import escape
import json
import math
from pathlib import Path
import re


TEMPLATE = Path(__file__).resolve().parents[1] / "assets" / "review.html"


def reconcile(paths):
    fields, notes, seen_notes, conflicts = {}, [], set(), []
    for path in sorted(set(map(Path, paths))):
        states = json.loads(path.read_text())
        for version, state in states.items():
            version_number = re.search(r"(\d+)$", version)
            order = int(version_number.group()) if version_number else -1
            for key, item in state.get("items", {}).items():
                if not item.get("named") or ("value" not in item and "checked" not in item):
                    continue
                value = item["value"] if "value" in item else item["checked"]
                stamp = item.get("changedAt", 0)
                if (type(stamp) not in (int, float) or not math.isfinite(stamp)
                        or type(value) not in (str, bool)):
                    raise ValueError(f"{path}: invalid saved field {key}")
                candidate = dict(value=value, changedAt=stamp, version=version,
                                 stateFile=str(path), versionOrder=order)
                previous = fields.get(key)
                if previous and stamp == previous["changedAt"] and value != previous["value"]:
                    conflicts.append(dict(field=key, candidates=[previous.copy(), candidate.copy()]))
                if previous is None or (stamp, order, str(path)) > (
                        previous["changedAt"], previous["versionOrder"], previous["stateFile"]):
                    fields[key] = candidate
            for note in state.get("notes", []):
                identity = json.dumps([version, note], sort_keys=True, ensure_ascii=False)
                if identity not in seen_notes:
                    seen_notes.add(identity)
                    notes.append(dict(note=note, version=version, stateFile=str(path)))
    return dict(fields=fields, notes=notes, conflicts=conflicts)


def apply_fields(review, ledger):
    result = deepcopy(review)
    cards = result["cards"]
    identities = set()
    controls = set()
    for card in cards:
        key = card["id"]
        if not re.fullmatch(r"[A-Za-z][A-Za-z0-9-]*", key) or key in identities:
            raise ValueError(f"Invalid or duplicate card ID: {key}")
        identities.add(key)
        for action in card["actions"]:
            if action.get("multi"):
                checked = action.setdefault("checked", {})
                for option in action["options"]:
                    choice = re.sub(r"[^a-z0-9]+", "-", option.lower()).strip("-")
                    name = f'{action["id"]}--{choice}'
                    if not choice or name in controls:
                        raise ValueError(f"Invalid or duplicate control ID: {name}")
                    controls.add(name)
                    saved = ledger["fields"].get(name, {}).get("value")
                    if isinstance(saved, bool):
                        checked[choice] = saved
                    checked.setdefault(choice, False)
            for suffix, target in (("", "value"), ("-discussion", "note")):
                name = action["id"] + suffix
                if not re.fullmatch(r"[A-Za-z][A-Za-z0-9-]*", name) or name in controls:
                    raise ValueError(f"Invalid or duplicate control ID: {name}")
                controls.add(name)
                if name in ledger["fields"]:
                    action[target] = ledger["fields"][name]["value"]
                action.setdefault(target, "")
        name = key + "-reviewed"
        if name in controls:
            raise ValueError(f"Duplicate control ID: {name}")
        controls.add(name)
        saved = ledger["fields"].get(name, {}).get("value", card.get("reviewState", "TODO"))
        if saved not in ("TODO", "Done"):
            raise ValueError(f"Invalid review progress for {key}: {saved}")
        card["reviewState"] = saved
        card["ownerNotes"] = [a["note"] for a in card["actions"] if a["note"]]
        card["ownerChoices"] = [a["value"] for a in card["actions"] if a.get("value")] + [
            f'{a["id"]}: {k}' for a in card["actions"] for k, v in a.get("checked", {}).items() if v]
    return result


STAR_CHOICES = ["Ignore", "Dig deeper", "Install", "What was this again?"]
STAR_RANK = {"install": 0, "dig-deeper": 1, "what-was-this-again": 2, "ignore": 3}


def stars_to_cards(review):
    """Turn the review's `stars` list into one card per starred repository, in a Stars section."""
    stars = review.get("stars") or []
    if not stars:
        return review
    result = deepcopy(review)
    meta = result.get("starsMeta", {})
    since = (meta.get("since") or "")[:10]
    lead = (f"Every repository you starred since {since}. " if since else "Every repository you starred this week. ") + (
        "Ignore is preselected; the suggestion under each one says what we would do and why.")
    sections = result.setdefault("cardSections", [])
    if not any(s["id"] == "stars" for s in sections):
        sections.append(dict(id="stars", title="Stars", kind="Your stars", colour="#b8860b", icon="read", lead=lead))
    for star in sorted(stars, key=lambda x: (STAR_RANK.get(x.get("suggested", "ignore"), 3), x.get("starred_at", ""))):
        suggested = next((c for c in STAR_CHOICES if re.sub(r"[^a-z0-9]+", "-", c.lower()).strip("-") == star.get("suggested")),
                         "Ignore")
        result["cards"].append(dict(
            id=star["id"], section="stars", title=star["full_name"], teaser=star.get("what", ""),
            status="Starred " + star.get("starred_at", "")[:10], origin=["GitHub star"], blips=[], text=[],
            reviewState="TODO",
            fields=[["What it is", star.get("what")], ["Why it might matter", star.get("why")],
                    ["Already have", star.get("already")], ["What install means", star.get("install_path")],
                    ["Suggested", f"{suggested}: {star.get('reason', '')}"]],
            sources=[["GitHub", star["url"]]],
            actions=[dict(id=star["id"] + "-call", label="Your call", options=STAR_CHOICES, value="Ignore", buttons=True,
                          note="")]))
    return result


def render(review, *, states=(), title="Practice watch", date="", version="", intro="", path=""):
    ledger = reconcile(states)
    data = apply_fields(stars_to_cards(review), ledger)
    encoded = json.dumps(data, ensure_ascii=False).replace("<", "\\u003c")
    markup = TEMPLATE.read_text()
    replacements = {
        "%%REVIEW_JSON%%": encoded,
        "%%PAGE_META%%": json.dumps(dict(path=str(path), title=" · ".join(filter(None, [title, date, version])),
                                           version=version), ensure_ascii=False).replace("<", "\\u003c"),
        "%%PAGE_TITLE%%": escape(" · ".join(filter(None, [title, date, version]))),
        "%%DATE_VERSION%%": escape(" · ".join(filter(None, [date, version]))),
        "%%INTRO%%": escape(intro or "Your decisions, checked work and remaining actions."),
    }
    markup = re.sub("|".join(map(re.escape, replacements)),
                    lambda match: replacements[match.group()], markup)
    return markup, ledger


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("review", type=Path, nargs="?", help="Canonical cards, sections and notes JSON")
    parser.add_argument("output", type=Path, nargs="?", help="New immutable HTML version")
    parser.add_argument("--states", action="append", default=[], metavar="GLOB",
                        help="All state files for this digest, across versions; repeatable")
    parser.add_argument("--ledger", type=Path, help="Write reconciled decisions and provenance as JSON")
    parser.add_argument("--title", default="Practice watch")
    parser.add_argument("--date", default="")
    parser.add_argument("--version")
    parser.add_argument("--intro", default="")
    parser.add_argument("--reconcile-only", action="store_true",
                        help="Export saved decisions to --ledger before curating the next cards")
    args = parser.parse_args()
    if args.reconcile_only:
        if not args.ledger or args.review or args.output:
            parser.error("--reconcile-only needs --ledger and no positional arguments")
    elif not args.review or not args.output or not args.version:
        parser.error("Rendering requires review, output and --version")
    if args.output and args.output.exists():
        parser.error(f"Version already exists: {args.output}")
    paths = []
    for pattern in args.states:
        matches = glob(pattern)
        if not matches:
            parser.error(f"State pattern matched no files: {pattern}")
        paths.extend(Path(path).resolve() for path in matches)
    protected = set(paths)
    if args.review:
        protected.add(args.review.resolve())
    if args.output:
        protected.add(args.output.resolve())
    if args.ledger and args.ledger.resolve() in protected:
        parser.error("The decisions ledger must differ from the review, HTML and input states")
    try:
        if args.reconcile_only:
            if not paths:
                parser.error("--reconcile-only requires saved state files")
            ledger = reconcile(paths)
        else:
            markup, ledger = render(json.loads(args.review.read_text()), states=paths,
                                    title=args.title, date=args.date, version=args.version, intro=args.intro,
                                    path=str(args.output.resolve()))
            with args.output.open("x") as stream:
                stream.write(markup)
        if args.ledger:
            ledger["updatedAt"] = datetime.now(timezone.utc).isoformat()
            ledger["completionMeaning"] = "Owner review progress, separate from requested work."
            args.ledger.write_text(json.dumps(ledger, indent=2, ensure_ascii=False) + "\n")
    except (ValueError, KeyError, TypeError, OSError) as error:
        parser.exit(2, f"{error}\n")
    if ledger["conflicts"]:
        print(f"Resolved {len(ledger['conflicts'])} equal-timestamp conflicts by version/path; inspect ledger.")


if __name__ == "__main__":
    main()
