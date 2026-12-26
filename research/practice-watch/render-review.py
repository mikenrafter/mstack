"""Render a Project Watch review from curated JSON into self-contained HTML."""

import argparse
from html import escape
import json
import math
from pathlib import Path
import re
from string import Template

TEMPLATE = Path(__file__).with_name("templates") / "review.html"
QUADRANTS = {
    "vocabularies and representations": "Vocabulary",
    "tests and diagnostics": "Testing",
    "delegation and feedback": "Delegation",
    "runtime and tooling": "Tooling",
}
RADII = {"Adopt": .12, "Trial": .23, "Assess": .34, "Hold": .44}


def choice(key, label, options):
    items = "".join(f'<option value="{escape(option)}">{escape(option)}</option>'
                    for option in options)
    return (f'<div class="action"><label class="choice" for="{key}">{escape(label)}</label>'
            f'<select id="{key}" data-name="{key}"><option value="">Choose</option>{items}</select>'
            f'<div class="discussion" hidden><label for="{key}-discussion">What should we discuss?</label>'
            f'<textarea id="{key}-discussion" data-name="{key}-discussion"></textarea></div></div>')


def paragraphs(values):
    return "".join(f"<p>{escape(value)}</p>" for value in values)


def evidence(item):
    links = []
    for label, url in item.get("sources", []):
        if not url.startswith(("https://", "http://")):
            raise ValueError(f"Expected an HTTP source URL: {url}")
        links.append(f'<a href="{escape(url)}">{escape(label)}</a>')
    return paragraphs(item["text"]) + (f"<p>{' · '.join(links)}</p>" if links else "")


def finding(item):
    key, title = item["id"], item["title"]
    controls = choice(key, f"What should we do about {title}?",
                      item.get("options", ["Try", "Skip finding", "Discuss"]))
    return (f'<details class="finding"><summary>{escape(title)}</summary>'
            f'{evidence(item)}{controls}</details>')


def radar(blips):
    filters = []
    for key, label, values in (("quadrant", "Quadrant", QUADRANTS), ("ring", "Ring", RADII)):
        options = "".join(f"<option>{escape(value)}</option>" for value in values)
        filters.append(f'<label>{label} <select id="{key}">'
                       f'<option value="">All {label.lower()}s</option>{options}</select></label>')

    labels, markers, groups = [], [], []
    for index, (quadrant, short) in enumerate(QUADRANTS.items()):
        labels.append(f'<span class="radar-quadrant q{index}">{short}</span>')
        group = [blip for blip in blips if blip["quadrant"] == quadrant]
        cards = []
        for ring, radius in RADII.items():
            ring_blips = [blip for blip in group if blip["ring"] == ring]
            for offset, blip in enumerate(ring_blips, 1):
                key, title = blip["id"], escape(blip["title"])
                angle = math.pi / 2 * (index + offset / (len(ring_blips) + 1)) - math.pi
                x = .5 + radius * math.cos(angle)
                y = .5 + radius * math.sin(angle)
                markers.append(
                    f'<button type="button" class="radar-marker" data-marker="{key}" '
                    f'aria-controls="blip-{key}" aria-pressed="false" aria-label="{key}: {title}, {ring}" '
                    f'style="--x:{x:.3%};--y:{y:.3%}">{int(key[2:])}</button>')
                controls = choice(f"radar-{key}", "What should we do about this idea?",
                                  ["Keep current ring", "Revisit next week", "Try the proposed check",
                                   "Put on hold", "Discuss"])
                moved = str(blip.get("moved", True)).lower()
                cards.append(
                    f'<details id="blip-{key}" class="blip" data-ring="{ring}" data-moved="{moved}">'
                    f'<summary>{title} <small>{key}</small><span class="ring {ring.lower()}">{ring}</span>'
                    f'</summary>{evidence(blip)}{controls}</details>')
        groups.append(f'<div data-quadrant="{quadrant}"><h3>{quadrant.capitalize()}</h3>'
                      f'{"".join(cards)}</div>')
    circles = "".join(f'<span aria-hidden="true" class="radar-ring" style="--size:{size}%"></span>'
                      for size in (33, 56, 77, 100))
    return ('<figure class="radar-figure"><figcaption>Practice radar</figcaption>'
            '<p>Select an idea to read its evidence and next check.</p>'
            f'<div class="radar-map">{"".join(labels)}<span aria-hidden="true" class="radar-cross"></span>'
            f'{circles}{"".join(markers)}</div><p class="radar-key"><strong>Center to edge</strong> '
            'Adopt · Trial · Assess · Hold</p></figure>'
            f'<div class="filters">{"".join(filters)}<label><input type="checkbox" id="moved"> '
            'This week only</label></div><p id="count" aria-live="polite"></p>'
            + "".join(groups))


def render(review):
    sections = []
    ids = set()
    groups = review.get("people", [])
    projects = review.get("projects", [])
    blips = review.get("radar", [])
    extra = review.get("sections", [])
    for item in [*projects, *blips, *extra, *(finding for group in groups for finding in group["findings"])]:
        key = item["id"]
        if not re.fullmatch(r"[a-zA-Z][a-zA-Z0-9-]*", key) or key in ids:
            raise ValueError(f"Invalid or duplicate ID: {key}")
        ids.add(key)
    for blip in blips:
        if (not re.fullmatch(r"B-[0-9]+", blip["id"]) or blip["quadrant"] not in QUADRANTS
                or blip["ring"] not in RADII):
            raise ValueError(f"Invalid radar entry: {blip['id']}")
    if groups:
        cards = "".join(f'<details class="source-group" open><summary><h3>{escape(group["name"])}</h3>'
                        f'</summary>{"".join(finding(item) for item in group["findings"])}</details>'
                        for group in groups)
        sections.append(("sources", "People and practices", cards))
    if projects or blips:
        cards = []
        for project in projects:
            title = escape(project["title"])
            options = (["Approve watch", "Skip proposal", "Discuss"] if project.get("proposed")
                       else ["Keep watching project", "Unwatch project", "Discuss"])
            controls = choice(f'watch-project-{project["id"]}', f"Future Practice Watch coverage of {project['title']}",
                              options)
            cards.append(f'<article><h3>{title}</h3>{evidence(project)}{controls}</article>')
        sections.append(("radar", "Projects and radar", "".join(cards) + (radar(blips) if blips else "")))
    sections.extend((section["id"], section["title"], evidence(section)) for section in extra)
    section_ids = [key for key, _, _ in sections]
    if len(set(section_ids)) != len(section_ids):
        raise ValueError("Section IDs must be unique")
    nav = "".join(f'<button type="button" data-jump="{key}">{escape(title)}</button>'
                  for key, title, _ in sections)
    body = "".join(
        f'<section id="{key}" data-part="{key}"><details class="top-section" open>'
        f'<summary><h2>{escape(title)}</h2></summary><div class="section-body">{content}</div>'
        '</details></section>' for key, title, content in sections)
    return Template(TEMPLATE.read_text()).substitute(date=escape(review["date"]), nav=nav, body=body)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("review", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    args.output.write_text(render(json.loads(args.review.read_text())))
