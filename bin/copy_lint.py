"""copy-lint: measure a Markdown draft and route the evidence to the owner's writing rules.

Usage:
  copy-lint --profile P --audience A [--glossary audience.json] [--bounds bounds.json] draft.md

Prints one JSON report on stdout and exits 0 when the checks complete, even with findings.
An invalid bounds file, an unreadable draft or glossary, or a missing or failing Vale
setup exits 2 with the reason on stderr and empty stdout.

Spans are half-open UTF-8 byte offsets into the exact draft bytes. An unplaced Vale alert
has `placed: false`, `span: null`, Vale's line and starting column, and a reason. Its text
comes from Vale. Placement requires balanced inline delimiters in a classified Markdown
block. Headings, list-item and blockquote starts, fences, and blank lines bound the scan.
Exact columns must identify an eligible source occurrence. A whole-line alert can use
the sole eligible occurrence on that line if its literal text equals Vale's match.
A second alert for the same check and match on that line makes whole-line placement
ambiguous. Other alerts stay unplaced.

Only the Python standard library and `vale` on PATH are used. Bundled assets live in
copy-lint-data/ beside this file.
"""

import argparse
import bisect
import hashlib
import json
import math
import re
import shutil
import subprocess
import sys
import tempfile
from collections import Counter
from fractions import Fraction
from itertools import accumulate
from pathlib import Path

DATA = Path(__file__).resolve().parent / "copy-lint-data"
SCHEMA_VERSION = 1
METRICS = (
    "sentence_words", "paragraph_words", "hyphens_per_100_words",
    "semicolons_per_100_words", "sentence_length_cv",
)
MIN_RATE_WORDS = 50
MIN_BURST_SENTENCES = 8
HYPHENS = "-‐‑"


class StartupError(Exception):
    pass


# ---------------------------------------------------------------- inputs

def read_json(path, what, bundled=False):
    try:
        raw = Path(path).read_bytes().decode("utf-8")
        return json.loads(raw, parse_constant=_reject_constant)
    except (OSError, UnicodeDecodeError, ValueError) as error:
        kind = "bundled " if bundled else ""
        raise StartupError(f"cannot read {kind}{what} {path}: {error}")


def _reject_constant(name):
    raise ValueError(f"{name} is not a valid number")


def is_number(value):
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def is_finite(value):
    # JSON parses an out-of-range exponent such as 1e309 to infinity. Integers are exact, so they stay finite.
    return not isinstance(value, float) or math.isfinite(value)


def load_bounds(path, bundled):
    data = read_json(path, "bounds file", bundled)
    problem = None
    if not isinstance(data, dict):
        problem = "top level must be an object"
    elif not isinstance(data.get("version"), str) or not isinstance(data.get("status"), str):
        problem = "version and status must be strings"
    elif not isinstance(data.get("bounds"), dict):
        problem = "bounds must be an object"
    else:
        for metric in METRICS:
            entry = data["bounds"].get(metric)
            if not (isinstance(entry, dict) and is_number(entry.get("min"))
                    and is_number(entry.get("max"))):
                problem = f"bounds.{metric} needs numeric min <= max, both at least 0"
                break
            # tq-mutant M-121 skip-the-branch assumes=A-21 killed-by=test_a_bounds_file_with_a_non_finite_number_fails_before_the_draft_is_read
            # | if False:
            if not (is_finite(entry["min"]) and is_finite(entry["max"])):
                problem = f"bounds.{metric} needs finite numbers, but min or max is out of range"
                break
            if not 0 <= entry["min"] <= entry["max"]:
                problem = f"bounds.{metric} needs numeric min <= max, both at least 0"
                break
    if problem:
        raise StartupError(f"invalid bounds file {path}: {problem}")
    return data


def read_glossary(path):
    if path is None:
        return {}
    data = read_json(path, "glossary file")
    if not isinstance(data, dict):
        raise StartupError(f"invalid glossary file {path}: expected a JSON object of term to meaning")
    return data


def exact(number):
    return Fraction(str(number))


# ---------------------------------------------------------------- markdown masking

FENCE = re.compile(r"^ {0,3}(`{3,}|~{3,})")
HEADING = re.compile(r"^ {0,3}#{1,6}(?:[ \t]+(.*?))?[ \t#]*$")
SETEXT_UNDERLINE = re.compile(r"^ {0,3}(?:=+|-+)[ \t]*$")
HRULE = re.compile(r"^ {0,3}([-*_])(?:[ \t]*\1){2,}[ \t]*$")
REFDEF = re.compile(r"^ {0,3}\[[^\]]+\]:[ \t]")
TABLE_ROW = re.compile(r"^[ \t]*\|")
TABLE_SEP = re.compile(r"^[ \t]*\|?[ \t]*:?-{3,}:?[ \t]*(?:\|[ \t]*:?-{3,}:?[ \t]*)*\|?[ \t]*$")
QUOTE = re.compile(r"^[ \t]*(?:>[ \t]?)+")
LIST_MARK = re.compile(r"^[ \t]*(?:[-*+]|\d{1,9}[.)])[ \t]+(?:\[[ xX]\][ \t]+)?")
CODE_SPAN = re.compile(r"(`+)(?!`)(.+?)(?<!`)\1(?!`)")
IMAGE = re.compile(r"!\[[^\]]*\]\([^)]*\)")
LINK = re.compile(r"\[([^\]]*)\]\(([^)]*)\)")
REFLINK = re.compile(r"\[([^\]]*)\](\[[^\]]*\])")
# A bare URL or path ends before the punctuation that closes the sentence around it.
# tq-mutant M-117 wrong-constant assumes=A-17 killed-by=test_punctuation_after_a_bare_url_or_path_still_ends_the_sentence
# | URL = re.compile(r"<https?://[^>\s]+>|(?:https?://|www\.)[^\s)>\]]+")
URL = re.compile(r"<https?://[^>\s]+>|(?:https?://|www\.)[^\s)>\]]*[^\s)>\].,;:!?'\"”’*_]")
HTML_TAG = re.compile(r"</?[A-Za-z][^>\n]*>")
ENTITY = re.compile(r"&#?\w+;")
# tq-mutant M-124 wrong-constant assumes=A-24 killed-by=test_punctuation_after_a_bare_url_or_path_still_ends_the_sentence
# | PATHLIKE = re.compile(r"(?<!\S)(?:[~.]?/)?[\w.-]+(?:/[\w.-]+)+/?(?!\S)")
PATHLIKE = re.compile(r"(?<!\S)(?:[~.]?/)?[\w.-]+(?:/[\w.-]*[\w-])+/?(?=[.,;:!?]*(?:\s|$))")


def blank(chars, start, end):
    for i in range(start, end):
        if chars[i] != "\n":
            chars[i] = " "


def mask_inline(chars, start, end):
    """Blank inline syntax in chars[start:end]. Inline code keeps one word, an 'x'."""
    line = chars[start:end]

    def local_blank(a, b):
        for i in range(a, b):
            line[i] = " "

    for m in CODE_SPAN.finditer("".join(line)):
        local_blank(m.start(), m.end())
        line[m.start()] = "x"
    for pattern in (IMAGE, URL, HTML_TAG, ENTITY, PATHLIKE):
        for m in pattern.finditer("".join(line)):
            local_blank(m.start(), m.end())
    flat = "".join(line)
    for m in LINK.finditer(flat):
        local_blank(m.start(), m.start(1))
        local_blank(m.end(1), m.end())
    flat = "".join(line)
    for m in REFLINK.finditer(flat):
        local_blank(m.start(), m.start(1))
        local_blank(m.end(1), m.end())
    chars[start:end] = line


def mask_comments(line, in_comment):
    """Replace HTML comment text in one line with spaces. Returns the line and whether a comment stays open."""
    out, pos = [], 0
    while pos < len(line):
        if in_comment:
            close = line.find("-->", pos)
            stop = len(line) if close < 0 else close + 3
            out.append(" " * (stop - pos))
            in_comment = close < 0
            pos = stop
        else:
            open_at = line.find("<!--", pos)
            if open_at < 0:
                out.append(line[pos:])
                break
            # tq-mutant M-116 wrong-constant assumes=A-16 killed-by=test_an_html_comment_masks_only_its_own_range
            # | out.append(" " * open_at + "    ")
            out.append(line[pos:open_at] + "    ")
            in_comment, pos = True, open_at + 4
    return "".join(out), in_comment


# A task-list checkbox opens an item's text. It is masked like the marker, but it is not part of the width
# that continuation lines indent to.
TASK_BOX = re.compile(r"\[[ xX]\](?:[ \t]+|$)")
LIST_ITEM_WIDTH = re.compile(r"[ \t]{0,3}(?:[-*+]|\d{1,9}[.)])[ \t]{1,4}")
ORDERED_MARK = re.compile(r"(\d{1,9})[.)][ \t]")
QUOTE_MARK = re.compile(r" {0,3}>[ ]?")


def indent_width(text, width):
    """Characters of leading whitespace that fill `width` columns (tabs stop at four), else None."""
    column = 0
    for count, char in enumerate(text):
        if column >= width:
            return count
        if char == " ":
            column += 1
        elif char == "\t":
            column += 4 - column % 4
        else:
            return None
    return len(text) if column >= width else None


def split_container(line, lists, new_items=True):
    """Strip the quote markers, list indentation and list marker that open a line.

    `lists` holds the content width of each open list item. Returns (offset of the line's own
    content, quote markers seen, list widths still open, whether this line starts an item).
    """
    pos, quotes, kept, starts_item = 0, 0, 0, False
    lists = list(lists)
    while True:
        rest = line[pos:]
        if kept < len(lists):
            used = indent_width(rest, lists[kept])
            if used is not None:
                pos, kept = pos + used, kept + 1
                continue
        quote = QUOTE_MARK.match(rest)
        if quote:
            pos, quotes = pos + quote.end(), quotes + 1
            continue
        item = LIST_ITEM_WIDTH.match(rest)
        if new_items and item and LIST_MARK.match(rest) and not HRULE.match(rest):
            # tq-mutant M-131 wrong-constant assumes=A-31 killed-by=test_a_task_list_checkbox_is_not_prose_and_does_not_move_the_item_width
            # | lists[kept:] = [LIST_MARK.match(rest).end()]
            lists[kept:] = [item.end()]
            pos, kept, starts_item = pos + item.end(), kept + 1, True
            continue
        return pos, quotes, lists[:kept], starts_item


class Prose:
    """The draft with non-prose blanked out, plus its blocks and headings."""

    def __init__(self, text):
        self.text = text
        chars = list(text)
        self.headings = []  # (start, end, text)
        self.inline_lines = []  # (start, end, kind, quote depth, list widths, starts item)
        lines = []  # (start, end, kind) with kind in {"prose", "list", "blank"}
        pos = 0
        raw = text.split("\n")
        fence = None  # (marker, quote markers, open list levels) of the fence that is open
        lists = []  # content width of each open list item
        in_comment = False
        in_table = False
        front = bool(raw) and raw[0].rstrip() == "---" and any(l.rstrip() == "---" for l in raw[1:])
        in_front = front
        for index, line in enumerate(raw):
            start, end = pos, pos + len(line)
            pos = end + 1
            kind, inline_kind = "blank", None
            if in_front:
                blank(chars, start, end)
                if index > 0 and line.rstrip() == "---":
                    in_front = False
                lines.append((start, end, kind))
                continue
            if fence:
                # A fence belongs to its quote and list item and ends when the line leaves either.
                offset, quotes, open_lists, _ = split_container(line, lists, new_items=False)
                # tq-mutant M-123 skip-the-branch assumes=A-23 killed-by=test_fenced_code_inside_a_quote_or_list_item_is_not_prose replaces=2
                # | if False:
                if line.strip() and (quotes < fence[1] or len(open_lists) < fence[2]) \
                        or (not line.strip() and quotes < fence[1]):
                    fence = None
                else:
                    blank(chars, start, end)
                    closing = FENCE.match(line[offset:])
                    if closing and closing.group(1)[0] == fence[0][0] and len(closing.group(1)) >= len(fence[0]) \
                            and not line[offset:].strip().strip(fence[0][0]):
                        fence = None
                    lines.append((start, end, kind))
                    # tq-mutant M-154 skip-the-branch assumes=A-54 killed-by=test_vale_inline_context_requires_a_classified_block_and_balanced_delimiters replaces=1
                    # | self.inline_lines.append((start, end, "paragraph", quotes, open_lists, False))
                    # | continue
                    continue
            line, in_comment = mask_comments(line, in_comment)
            for i, char in enumerate(line):
                if char == " " and text[start + i] != " ":
                    chars[start + i] = " "
            offset, quotes, open_lists, starts_item = split_container(line, lists)
            content = line[offset:]
            # tq-mutant M-115 wrong-constant assumes=A-15 killed-by=test_fenced_code_inside_a_quote_or_list_item_is_not_prose
            # | open_fence = FENCE.match(line)
            open_fence = FENCE.match(content)
            if open_fence:
                lists = open_lists
                fence = (open_fence.group(1), quotes, len(open_lists))
                blank(chars, start, end)
            elif TABLE_ROW.match(content) or (
                    "|" in content and (in_table or (index + 1 < len(raw) and TABLE_SEP.match(
                        raw[index + 1][split_container(raw[index + 1], open_lists)[0]:])
                        and "|" in raw[index + 1]))):
                inline_kind = "uncertain"
                lists = open_lists
                in_table = True
                blank(chars, start, end)
            elif HEADING.match(content):
                inline_kind = "heading"
                lists = open_lists
                in_table = False
                m = HEADING.match(content)
                blank(chars, start, end)
                if m.group(1):
                    self.headings.append((start + offset + m.start(1), start + offset + m.end(1),
                                          text[start + offset + m.start(1):start + offset + m.end(1)]))
            elif HRULE.match(content) or REFDEF.match(content):
                inline_kind = "separator"
                lists = open_lists
                in_table = False
                blank(chars, start, end)
            elif not content.strip():
                in_table = False
                if line.strip():  # only markers, such as "> " or an empty list item
                    lists = open_lists if starts_item else lists
                    blank(chars, start, end)
            else:
                lists = open_lists
                in_table = False
                box = TASK_BOX.match(content) if starts_item else None
                # tq-mutant M-130 wrong-constant assumes=A-30 killed-by=test_a_task_list_checkbox_is_not_prose_and_does_not_move_the_item_width
                # | lead = offset
                lead = offset + (box.end() if box else 0)
                blank(chars, start, start + lead)
                mask_inline(chars, start + lead, end)
                kind = "list" if starts_item else "prose"
                if SETEXT_UNDERLINE.match(content.rstrip("\r")):
                    inline_kind = "separator"
                elif indent_width(content, 4) is not None:
                    inline_kind = "uncertain"
                elif starts_item and any(int(mark[1]) != 1 for mark in ORDERED_MARK.finditer(line, 0, offset)):
                    inline_kind = "ordered item not starting at one"
                else:
                    inline_kind = "paragraph"
            if inline_kind:
                self.inline_lines.append((start, end, inline_kind, quotes, open_lists, starts_item))
            lines.append((start, end, kind))
        self.masked = "".join(chars)
        self.blocks = []  # (start, end, is_list)
        current = None
        for start, end, kind in lines:
            if kind == "blank" or not self.masked[start:end].strip():
                current = None
            elif kind == "list":
                current = [start, end, True]
                self.blocks.append(current)
            elif current is None:
                current = [start, end, False]
                self.blocks.append(current)
            else:
                current[1] = end
        self.block_starts = [block[0] for block in self.blocks]

    def block_at(self, position):
        """Index of the prose block that holds the character at `position`, or None."""
        index = bisect.bisect_right(self.block_starts, position) - 1
        return index if index >= 0 and position < self.blocks[index][1] else None


# ---------------------------------------------------------------- words and sentences

WORD = re.compile(r"\d+(?:[.,]\d+)+(?![^\W_])|[^\W_]+(?:['’‐‑-][^\W_]+)*")
TERMINATOR = re.compile(r"[.!?…]+[\"'”’)\]*_]*(?=\s|$)")
ABBREVIATIONS = {"dr", "mr", "mrs", "ms", "prof", "sr", "jr", "st", "vs", "inc", "ltd", "co",
                 "mt", "gen", "rev", "fig", "approx", "cf", "al", "e.g", "i.e"}


def is_boundary(block, match):
    core = re.match(r"[.!?…]+", match.group(0)).group(0)
    if core == ".":
        previous = re.search(r"([A-Za-z.]+)$", block[:match.start()])
        # tq-mutant M-106 condition assumes=A-06 killed-by=test_markdown_nonprose_cannot_change_counts_or_sample_eligibility
        # | if previous and previous.group(1).lower() in ():
        if previous and previous.group(1).lower() in ABBREVIATIONS:
            return False
    # An ellipsis before a lowercase word continues the sentence. Any other period before a lowercase
    # word ends it, so "iOS", "iPhone" and "npm" can begin the next one.
    # tq-mutant M-118 boundary assumes=A-18 killed-by=test_a_period_before_a_lowercase_word_ends_a_sentence_unless_it_is_an_abbreviation
    # | if set(core) == {"."} and block[match.end():].lstrip()[:1].islower():
    if len(core) > 1 and set(core) == {"."} and block[match.end():].lstrip()[:1].islower():
        return False
    return True


def split_sentences(block, base):
    """Absolute (start, end) character spans of sentences in a masked block."""
    spans = []

    def add(start, end, closed):
        piece = block[start:end]
        if not WORD.search(piece):
            return
        start += len(piece) - len(piece.lstrip())
        if not closed:
            end = start + len(block[start:end].rstrip())
        spans.append((base + start, base + end))

    position = 0
    for match in TERMINATOR.finditer(block):
        if is_boundary(block, match):
            add(position, match.end(), True)
            position = match.end()
    add(position, len(block), False)
    return spans


class Analysis:
    def __init__(self, source):
        self.source = source
        self.text = source.decode("utf-8")
        self.prose = Prose(self.text)
        self.masked = self.prose.masked
        if self.text.isascii():
            self.offsets = None
        else:
            self.offsets = [0] + list(accumulate(len(c.encode("utf-8")) for c in self.text))
        self.sentences = []  # (start, end, words, is_list)
        self.paragraphs = []  # (start, end, words)
        self.marks = {"hyphens": [], "semicolons": []}
        self.total_words = 0
        for start, end, is_list in self.prose.blocks:
            block = self.masked[start:end]
            spans = split_sentences(block, start)
            if not spans:
                continue
            counts = []
            for s, e in spans:
                e = self.extend_end(s, e, end)
                words = len(WORD.findall(self.masked[s:e]))
                self.sentences.append((s, e, words, is_list))
                counts.append(words)
            self.total_words += sum(counts)
            if not is_list:
                self.paragraphs.append((spans[0][0], self.sentences[-1][1], sum(counts)))
            for i in range(start, end):
                if self.masked[i] in HYPHENS:
                    self.marks["hyphens"].append(i)
                elif self.masked[i] == ";":
                    self.marks["semicolons"].append(i)
        self.span = (
            (self.sentences[0][0], self.sentences[-1][1]) if self.sentences else None)

    def extend_end(self, start, end, limit):
        # Keep trailing link syntax that was blanked, such as "](url)", inside the sentence text.
        while end < limit and not self.text[end].isspace() and self.masked[end] == " ":
            end += 1
        return end

    def byte(self, index):
        # tq-mutant M-111 wrong-constant assumes=A-11 killed-by=test_report_identifies_source_and_routes_unicode_byte_spans
        # | return index
        return index if self.offsets is None else self.offsets[index]

    def span_of(self, start, end):
        return {"start": self.byte(start), "end": self.byte(end)}

    def slice(self, start, end):
        return self.text[start:end]


# ---------------------------------------------------------------- bounds findings

def bound_row(analysis, evidence, start, end, metric, observed, limits, rule, suggestion,
              text=True, supporting=None):
    row = {
        "type": "bound",
        "evidence": evidence,
        "span": analysis.span_of(start, end),
        "text": analysis.slice(start, end) if text else None,
        "bound": {"metric": metric, "observed": observed,
                  "min": limits["min"], "max": limits["max"]},
        "severity": "advice",
        "rule": rule,
        "suggestion": suggestion,
    }
    if supporting is not None:
        row["supporting_spans"] = supporting
    return row


def outside(value, limits):
    return value < exact(limits["min"]) or value > exact(limits["max"])


def check_bounds(analysis, bounds):
    # tq-mutant M-104 wrong-fallback assumes=A-04 killed-by=test_supplied_versioned_bounds_allow_both_exact_punctuation_edges replaces=1
    # | limits = bounds["bounds"] | {"hyphens_per_100_words": {"min": 0, "max": 2},
    # |                              "semicolons_per_100_words": {"min": 0, "max": 0.5}}
    limits = bounds["bounds"]
    findings = []
    for start, end, words, is_list in analysis.sentences:
        # tq-mutant M-101 boundary assumes=A-01 killed-by=test_sentence_bounds_include_five_and_forty_words
        # | if words <= limits["sentence_words"]["min"] or words >= limits["sentence_words"]["max"]:
        if outside(Fraction(words), limits["sentence_words"]):
            if words < limits["sentence_words"]["min"]:
                rule = "plain-writing#mechanics"
                suggestion = ("Read this with the previous sentence. "
                              "Keep it short if it states a distinct fact.")
            else:
                rule = "unslop#28"
                suggestion = ("Find the distinct claims in this sentence. "
                              "Split it, or cut a clause that carries no claim.")
            findings.append(bound_row(analysis, "sentence_word_count", start, end,
                                      "sentence_words", words, limits["sentence_words"], rule, suggestion))
    for start, end, words in analysis.paragraphs:
        # tq-mutant M-102 boundary assumes=A-02 killed-by=test_paragraph_bounds_include_twelve_and_two_hundred_words
        # | if words <= limits["paragraph_words"]["min"] or words >= limits["paragraph_words"]["max"]:
        if outside(Fraction(words), limits["paragraph_words"]):
            if words < limits["paragraph_words"]["min"]:
                suggestion = ("Check what reader question this paragraph answers. "
                              "Merge it into a neighbour that shares its purpose, or keep it if it stands alone.")
            else:
                suggestion = ("Check what reader question this paragraph answers. "
                              "Split it where the question changes, or cut sentences that answer none.")
            findings.append(bound_row(analysis, "paragraph_word_count", start, end,
                                      "paragraph_words", words, limits["paragraph_words"],
                                      "writing-copy#rule-2", suggestion))
    checks = {}
    eligible = analysis.total_words >= MIN_RATE_WORDS
    checks["rates"] = {
        "status": "evaluated" if eligible else "insufficient_sample",
        "prose_words": analysis.total_words,
        "hyphens": len(analysis.marks["hyphens"]),
        "semicolons": len(analysis.marks["semicolons"]),
    }
    if eligible:
        rates = (
            ("hyphens", "hyphens_per_100_words", "hyphen_rate", "unslop#13",
             "Review each marked hyphen used as a dash and rewrite it as two sentences. "
             "Keep hyphens inside compound words."),
            ("semicolons", "semicolons_per_100_words", "semicolon_rate", "plain-writing#mechanics",
             "Review each marked semicolon. Split independent clauses into sentences where that helps."),
        )
        for key, metric, evidence, rule, over in rates:
            marks = analysis.marks[key]
            rate = Fraction(len(marks) * 100, analysis.total_words)
            # tq-mutant M-103 wrong-constant assumes=A-03 killed-by=test_punctuation_bounds_count_three_hyphens_and_any_semicolon
            # | if outside(Fraction(str(round(float(rate), 2))), limits[metric]):
            if outside(rate, limits[metric]):
                if rate > exact(limits[metric]["max"]):
                    suggestion, supporting = over, [analysis.span_of(i, i + 1) for i in marks]
                else:
                    suggestion = ("The rate is under this bounds file's minimum. Treat it as a hint "
                                  "and add nothing only to change the number.")
                    supporting = None
                findings.append(bound_row(
                    analysis, evidence, analysis.span[0], analysis.span[1], metric, float(rate),
                    limits[metric], rule, suggestion, text=False, supporting=supporting))
    lengths = [words for _, _, words, _ in analysis.sentences]
    eligible = len(lengths) >= MIN_BURST_SENTENCES
    checks["burstiness"] = {
        "status": "evaluated" if eligible else "insufficient_sample",
        "sentences": len(lengths), "cv": None,
    }
    if eligible:
        count, total, squares = len(lengths), sum(lengths), sum(w * w for w in lengths)
        numerator = count * squares - total * total  # cv squared is numerator / total squared
        cv = math.sqrt(numerator) / total
        checks["burstiness"]["cv"] = cv
        cv_squared = Fraction(numerator, total * total)
        low, high = exact(limits["sentence_length_cv"]["min"]), exact(limits["sentence_length_cv"]["max"])
        # tq-mutant M-105 boundary assumes=A-05 killed-by=test_burstiness_uses_population_cv_and_inclusive_edges
        # | if cv_squared <= low * low or cv_squared >= high * high:
        if cv_squared < low * low or cv_squared > high * high:
            ordered = sorted(analysis.sentences, key=lambda row: row[2])
            extremes = [ordered[0], ordered[-1]]
            if cv_squared < low * low:
                suggestion = ("Look at adjacent sentences of similar length for repeated setup or syntax. "
                              "Vary them only where that helps the reader.")
            else:
                suggestion = ("Inspect the longest and shortest sentences for a dense clause or an empty kicker. "
                              "Keep variation that helps the reader.")
            findings.append(bound_row(
                analysis, "sentence_length_cv", analysis.span[0], analysis.span[1], "sentence_length_cv",
                cv, limits["sentence_length_cv"], "writing-copy#rule-2", suggestion, text=False,
                supporting=[analysis.span_of(s, e) for s, e, _, _ in extremes]))
    return findings, checks


# ---------------------------------------------------------------- context

APPARATUS = {"round", "slice", "holdout", "ledger", "agent", "subagent", "orchestrator"}
MODEL_NAMES = {"Sol", "Opus", "Sonnet", "Haiku", "Fable", "Codex"}
COMMON_ACRONYMS = {"OK", "US", "UK", "EU", "AM", "PM", "TV", "PDF", "URL", "ID", "FAQ", "USB",
                   "SMS", "PIN", "ATM", "DVD", "CD", "AI"}
SMALL_WORDS = {"of", "the", "and", "for", "a", "an", "to", "in", "on"}
TERM_ADVICE = {
    "holdout": ("State what the test verified if that detail matters to users. "
                "Link the test when readers can use it."),
}
ACRONYM = re.compile(r"[A-Z][A-Z0-9]+")


def lemmas(word):
    word = word.lower()
    found = {word}
    if word.endswith("es"):
        found.add(word[:-2])
    if word.endswith("s"):
        found.add(word[:-1])
    return found


def spells(acronym, words):
    """True when `words` spell out `acronym`: one initial per word, except that a connector such as
    "of" may carry a letter (TOS for Terms of Service) or carry none (DW for Department of Water)."""
    letters = acronym.lower()
    if not words or words[0].lower() in SMALL_WORDS or words[-1].lower() in SMALL_WORDS:
        return False

    def fit(i, j):
        if j == len(words):
            return i == len(letters)
        word = words[j].lower()
        # tq-mutant M-119 skip-the-branch assumes=A-19 killed-by=test_an_acronym_is_defined_by_the_words_that_spell_it_beside_it
        # | if i < len(letters) and word not in SMALL_WORDS and word[0] == letters[i] and fit(i + 1, j + 1):
        if i < len(letters) and word[0] == letters[i] and fit(i + 1, j + 1):
            return True
        # tq-mutant M-125 skip-the-branch assumes=A-25 killed-by=test_an_acronym_is_defined_by_the_words_that_spell_it_beside_it
        # | return False
        return word in SMALL_WORDS and fit(i, j + 1)

    return fit(0, 0)


# Words that sit directly before "(ACRONYM)": no punctuation and no blank line between them.
ADJACENT = re.compile(r"(?:[\w'’‐‑-]|[ \t]|\n(?![ \t]*\n))*")


def is_defined_acronym(prose, tokens, index):
    masked = prose.masked
    token = tokens[index]
    word = token.group(0)
    before = masked[token.start() - 1:token.start()]
    after = masked[token.end():token.end() + 1]
    if before == "(" and after == ")":
        for first in range(max(0, index - len(word) - 3), index):
            gap = masked[tokens[first].start():token.start() - 1]
            # tq-mutant M-120 skip-the-branch assumes=A-20 killed-by=test_an_acronym_cannot_borrow_words_from_an_earlier_sentence_or_paragraph
            # | if False:
            if not ADJACENT.fullmatch(gap):
                continue
            # A list marker starts a new block, so the previous item's words are not an expansion.
            # tq-mutant M-132 skip-the-branch assumes=A-32 killed-by=test_an_acronym_expansion_stays_inside_one_list_item_or_paragraph
            # | if False:
            if prose.block_at(tokens[first].start()) != prose.block_at(token.start()):
                continue
            if spells(word, [t.group(0) for t in tokens[first:index]]):
                return True
        return False
    follow = re.match(r"[ \t]*\(([^)]*)\)", masked[token.end():])
    if follow:
        inside = WORD.findall(follow.group(1))
        return any(spells(word, inside[first:]) for first in range(len(inside)))
    return False


def check_context(analysis, glossary):
    known = set()
    for term in glossary:
        known |= lemmas(str(term))
    masked = analysis.masked
    tokens = list(WORD.finditer(masked))
    seen, rows = set(), []
    starts = [s for s, _, _, _ in analysis.sentences]
    for index, token in enumerate(tokens):
        word = token.group(0)
        if ACRONYM.fullmatch(word) and word not in COMMON_ACRONYMS:
            key, evidence = word, "first_use_of_undefined_acronym"
            familiar = word.lower() in known
            defined = is_defined_acronym(analysis.prose, tokens, index)
            if key in seen:
                continue
            seen.add(key)
            # tq-mutant M-109 condition assumes=A-09 killed-by=test_context_depends_on_the_audience_and_records_first_use
            # | if defined:
            if familiar or defined:
                continue
            advice = (f"Spell out {word} on first use and give the short form in parentheses, "
                      "or replace it with the plain term.")
        else:
            wanted = word in MODEL_NAMES or bool(lemmas(word) & APPARATUS)
            if not wanted:
                continue
            key = word if word in MODEL_NAMES else sorted(lemmas(word) & APPARATUS)[0]
            if key in seen:
                continue
            seen.add(key)
            if lemmas(word) & known:
                continue
            evidence = "first_use_with_no_audience_glossary_entry"
            advice = TERM_ADVICE.get(key) or (
                f"Define {word} on first use or name what the reader can observe instead. "
                "The audience glossary does not list it.")
        s, e = token.start(), token.end()
        at = bisect.bisect_right(starts, s) - 1
        sentence = None
        if at >= 0 and analysis.sentences[at][0] <= s < analysis.sentences[at][1]:
            ss, se = analysis.sentences[at][:2]
            sentence = {"span": analysis.span_of(ss, se), "text": analysis.slice(ss, se)}
        heading = None
        for hs, he, ht in analysis.prose.headings:
            if hs < s:
                heading = {"span": analysis.span_of(hs, he), "text": ht}
        rows.append({
            "type": "context", "evidence": evidence, "span": analysis.span_of(s, e),
            "text": analysis.slice(s, e), "bound": None, "severity": "review",
            "rule": "writing-copy#rules-2-4", "suggestion": advice,
            "sentence": sentence, "heading": heading,
        })
    return rows, {"status": "evaluated", "glossary_terms": len(glossary)}


# ---------------------------------------------------------------- figurative inventory

SP = r"(?:[ \t]+|[ \t]*\n[ \t]*)"
IDIOMS = [
    "north star", "move the needle", "low-hanging fruit", "low hanging fruit", "silver bullet",
    "game changer", "game-changer", "deep dive", "tip of the iceberg", "elephant in the room",
    "boil the ocean", "perfect storm", "double-edged sword", "paradigm shift",
    "needle in a haystack", "under the hood", "heavy lifting", "secret sauce", "rabbit hole",
    "moving parts", "hit the ground running", "on the same page", "raise the bar",
    "take it to the next level", "substrate", "flywheel", "bedrock", "nexus", "endgame",
    "gold-plating",
]
CLAUSE_WORDS = ("would|will|could|should|might|may|can|must|to|that|who|which|in|on|at|for|and|or|"
                "but|if|when|with|of|from|by|is|was|are|were|has|had|does|did")
SIMILE = (r"\b(?:acts?|acted|acting|works?|worked|working|feels?|felt|looks?|looked|sounds?|sounded|"
          r"behaves?|behaved|runs?|ran|is|are|was|were|be|been|just|much|something|nothing|more|less)"
          + SP + r"(like" + SP + r"an?" + SP + r"[^\W\d_]+(?:" + SP + r"(?!(?:" + CLAUSE_WORDS +
          r")\b)[^\W\d_]+)?)")
IDIOM = r"\b(?:" + "|".join(i.replace(" ", SP) for i in IDIOMS) + r")\b"
FIGURATIVE = re.compile(IDIOM + "|" + SIMILE, re.IGNORECASE)


def check_figurative(analysis):
    rows = []
    for match in FIGURATIVE.finditer(analysis.masked):
        group = 1 if match.group(1) else 0
        s, e = match.start(group), match.end(group)
        rows.append({
            "type": "figurative", "evidence": "figurative_candidate", "span": analysis.span_of(s, e),
            "text": analysis.slice(s, e), "bound": None, "severity": "review",
            # tq-mutant M-110 constant assumes=A-10 killed-by=test_figurative_spans_are_inventory_for_a_reader
            # | "rule": "unslop#26-27", "suggestion": "Rewrite this phrase in literal terms.",
            "rule": "unslop#26-27", "suggestion": None,
        })
    return rows, {"status": "inventory_only"}


# ---------------------------------------------------------------- vale

# tq-mutant M-147 wrong-constant assumes=A-47 killed-by=test_vale_leaves_alerts_with_misleading_source_copies_unplaced
# | VALE_TAG = HTML_TAG
VALE_TAG = re.compile(r"""</?[A-Za-z](?:[^<>"']|"[^"]*"|'[^']*')*>""")
VALE_DESTINATION = (
    r"""\([ \t\r\n]*(?:<[^>]*>|(?:\\.|[^()\\\s]|\([^()\\\s]*\))*)"""
    r"""(?:[ \t\r\n]+(?:"(?:\\.|[^"\\])*"|'(?:\\.|[^'\\])*'))?[ \t\r\n]*\)"""
)
# tq-mutant M-148 wrong-constant assumes=A-48 killed-by=test_vale_leaves_alerts_with_misleading_source_copies_unplaced
# | VALE_TARGET = re.compile(VALE_DESTINATION + r"|\[[^\]]*\]")
VALE_TARGET = re.compile(VALE_DESTINATION + r"|\[(?:\\.|[^\]\\])*\]")


# Inline Markdown syntax that can sit between two characters Vale sees as adjacent.
# A link target may carry a title, so it may hold whitespace.
# tq-mutant M-129 wrong-constant assumes=A-29 killed-by=test_vale_whole_line_requires_a_unique_candidate
# | MARKUP = r"(?:\*+|_+|~+|`+|\\|\[|\]\([^)\s]*\)|</?[A-Za-z][^>]*>)"
MARKUP = r"(?:\*+|_+|~+|`+|\\|\[|\](?:" + VALE_TARGET.pattern + r")?|" + VALE_TAG.pattern + ")"


def rendered_text_pattern(match):
    """The source form of Vale's rendered text: one group per character or run of blanks, with inline
    markup allowed between them."""
    parts = [r"([ \t]+)" if char.isspace() else "(" + re.escape(char) + ")" for char in match]
    # tq-mutant M-126 skip-the-branch assumes=A-26 killed-by=test_vale_whole_line_requires_a_unique_candidate
    # | return re.compile(re.escape(match))
    return re.compile((MARKUP + "*").join(parts))


# tq-mutant M-136 wrong-fallback assumes=A-36 killed-by=test_vale_places_prose_after_escaped_or_code_delimiters
# | VALE_DELIMITER = re.compile(r"`+|\[|\]|</?[A-Za-z]")
VALE_DELIMITER = re.compile(r"\\[^\w\s]|`+|\[|\]|</?[A-Za-z]")
# tq-mutant M-145 wrong-constant assumes=A-45 killed-by=test_vale_leaves_alerts_with_misleading_source_copies_unplaced
# | VALE_WORD_CHARACTER = re.compile(r"[^\W_]")
VALE_WORD_CHARACTER = re.compile(r"\w")


def vale_inline_blocks(lines):
    """Map each line start to the shared [start, end, boundary_known] of its block."""
    blocks = {}
    block = None
    previous_heading, previous_quotes, previous_lists = False, 0, []
    for start, end, kind, quotes, lists, starts_item in lines:
        # tq-mutant M-152 skip-the-branch assumes=A-52 killed-by=test_vale_code_columns_after_a_markdown_boundary_remain_unplaced
        # | if False:
        if kind == "separator":
            continue
        # tq-mutant M-150 wrong-constant assumes=A-50 killed-by=test_vale_code_columns_after_a_markdown_boundary_remain_unplaced
        # | heading = False
        heading = kind == "heading"
        # tq-mutant M-153 wrong-constant assumes=A-53 killed-by=test_vale_inline_context_requires_a_classified_block_and_balanced_delimiters
        # | new_quote = False
        new_quote = quotes > previous_quotes
        # tq-mutant M-157 boundary assumes=A-57 killed-by=test_vale_inline_context_requires_a_classified_block_and_balanced_delimiters
        # | separated = block is None
        separated = block is None or start != block[1] + 1
        # tq-mutant M-162 wrong-constant assumes=A-62 killed-by=test_vale_inline_context_requires_a_classified_block_and_balanced_delimiters replaces=4
        # | may_continue_paragraph = False
        may_continue_paragraph = (
            kind == "ordered item not starting at one" and len(lists) > len(previous_lists)
            and not (separated or previous_heading or new_quote)
        )
        # tq-mutant M-151 wrong-constant assumes=A-51 killed-by=test_vale_code_columns_after_a_markdown_boundary_remain_unplaced
        # | new_item = False
        new_item = starts_item and not may_continue_paragraph
        if separated or heading or previous_heading or new_item or new_quote:
            block = [start, end, True]
        else:
            block[1] = end
            # tq-mutant M-156 skip-the-branch assumes=A-56 killed-by=test_vale_inline_context_requires_a_classified_block_and_balanced_delimiters
            # | if False:
            if quotes < previous_quotes or lists != previous_lists:
                block[2] = False
        # tq-mutant M-161 skip-the-branch assumes=A-61 killed-by=test_vale_inline_context_requires_a_classified_block_and_balanced_delimiters
        # | if False:
        if kind == "uncertain":
            block[2] = False
        blocks[start] = block
        previous_heading, previous_quotes, previous_lists = heading, quotes, lists
    return blocks


def unlinted_ranges(text, start, end):
    """Return excluded inline ranges in one block, or None for unbalanced delimiters.

    Scan in source order so an escape, code span, tag or target can hide a delimiter.
    Constructs can wrap within the block.
    """
    # tq-mutant M-135 wrong-fallback assumes=A-35 killed-by=test_vale_places_prose_after_escaped_or_code_delimiters
    # | found = [(m.end(1), m.end(), "link target") for m in LINK.finditer(text, start, end)]
    found = []
    # tq-mutant M-137 wrong-fallback assumes=A-37 killed-by=test_vale_places_a_phrase_in_image_alt_text
    # | found.extend((*m.span(), "image") for m in IMAGE.finditer(text, start, end))
    pos, brackets = start, 0
    while delimiter := VALE_DELIMITER.search(text, pos, end):
        pos = delimiter.end()
        token = delimiter[0]
        if token.startswith("`"):
            close = re.compile(r"(?<!`)" + token + r"(?!`)").search(text, pos, end)
            # tq-mutant M-155 skip-the-branch assumes=A-55 killed-by=test_vale_inline_context_requires_a_classified_block_and_balanced_delimiters replaces=2
            # | if not close:
            # |     continue
            if not close:
                return None
            pos = close.end()
            found.append((delimiter.start(), pos, "inline code"))
        elif token == "[":
            brackets += 1
        elif token == "]":
            # tq-mutant M-159 wrong-fallback assumes=A-59 killed-by=test_vale_inline_context_requires_a_classified_block_and_balanced_delimiters
            # | if not brackets:
            # |     continue
            if not brackets:
                return None
            brackets -= 1
            # tq-mutant M-141 wrong-fallback assumes=A-41 killed-by=test_vale_does_not_place_an_alert_inside_a_complex_link_target
            # | target = re.compile(r"\([^)]*\)").match(text, pos, end)
            target = VALE_TARGET.match(text, pos, end)
            if target:
                pos = target.end()
                found.append((delimiter.start(), pos, "link target"))
            # tq-mutant M-140 skip-the-branch assumes=A-40 killed-by=test_vale_does_not_place_an_alert_inside_a_complex_link_target
            # | elif False:
            elif text.startswith(("(", "["), pos, end):
                return None
        elif token.startswith("<"):
            tag = VALE_TAG.match(text, delimiter.start(), end)
            # tq-mutant M-160 wrong-fallback assumes=A-60 killed-by=test_vale_inline_context_requires_a_classified_block_and_balanced_delimiters
            # | if not tag:
            # |     break
            if not tag:
                return None
            pos = tag.end()
            found.append((*tag.span(), "HTML tag"))
    # tq-mutant M-158 wrong-constant assumes=A-58 killed-by=test_vale_inline_context_requires_a_classified_block_and_balanced_delimiters
    # | return found
    return found if brackets == 0 else None


def has_vale_word_edges(text, start, end):
    # CLAIM(copy-lint-vale-spans): the bundled rules match whole phrases
    # [vale/styles/; test_vale_fallback_does_not_place_a_phrase_inside_a_longer_word].
    before = text[max(start - 1, 0):start]
    after = "_" if text.startswith(r"\_", end) else text[end:end + 1]
    # tq-mutant M-142 skip-the-branch assumes=A-42 killed-by=test_vale_fallback_does_not_place_a_phrase_inside_a_longer_word,test_vale_columns_cannot_place_a_phrase_inside_a_longer_word
    # | return True
    return not VALE_WORD_CHARACTER.search(before + after)


def place_whole_line_alert(text, match, start, end, excluded):
    # tq-mutant M-149 skip-the-branch assumes=A-49 killed-by=test_vale_whole_line_requires_a_unique_candidate
    # | if False:
    if any(not excluded(*entity.span()) for entity in ENTITY.finditer(text, start, end)):
        return None, "A character reference makes the eligible occurrences on Vale's line uncertain."
    pattern = rendered_text_pattern(match)
    candidates = []
    reason = "No source text matches Vale's alert on its reported line."
    # tq-mutant M-113 boundary assumes=A-13 killed-by=test_unplaceable_vale_alerts_keep_their_coordinates_and_the_rest_of_the_report
    # | for candidate in pattern.finditer(text, start):
    for candidate in pattern.finditer(text, start, end):
        if not has_vale_word_edges(text, *candidate.span()):
            reason = "Matching text on Vale's line cuts through a word or identifier."
            continue
        blocked_by = next(filter(None, (excluded(*candidate.span(group))
                                       for group in range(1, pattern.groups + 1))), None)
        # tq-mutant M-127 skip-the-branch assumes=A-27 killed-by=test_vale_whole_line_excludes_code_and_attributes
        # | if False:
        if blocked_by:
            reason = f"Matching text on Vale's line touches excluded Markdown ({blocked_by})."
            continue
        candidates.append(candidate)
    if not candidates:
        return None, reason
    # tq-mutant M-144 skip-the-branch assumes=A-44 killed-by=test_vale_whole_line_requires_a_unique_candidate
    # | if False:
    if len(candidates) > 1:
        return None, "Vale reported the whole line and multiple eligible occurrences exist."
    candidate = candidates[0]
    # tq-mutant M-143 skip-the-branch assumes=A-43 killed-by=test_vale_leaves_whole_line_formatted_alerts_unplaced,test_vale_alert_spanning_a_titled_link_is_preserved_unplaced
    # | if False:
    if candidate[0] != match:
        return None, "Vale reported the whole line and its only eligible occurrence includes formatting or different spacing."
    return candidate.span(), None


def place_vale_alerts(analysis, alerts):
    """Yield (character span, reason) pairs in alert order. Exactly one field is set."""
    text = analysis.text
    line_starts = [0] + [m.end() for m in re.finditer("\n", text)]
    blocks = vale_inline_blocks(analysis.prose.inline_lines)
    unlinted = {}
    repetitions = Counter((alert["Line"], alert["Check"], alert["Match"]) for alert in alerts)
    for alert in alerts:
        line = alert["Line"]
        if not 1 <= line <= len(line_starts):
            # tq-mutant M-139 wrong-fallback assumes=A-39 killed-by=test_unplaceable_vale_alerts_keep_their_coordinates_and_the_rest_of_the_report
            # | raise StartupError("Vale's reported line is outside the draft.")
            yield None, "Vale's reported line is outside the draft."
            continue
        start = line_starts[line - 1]
        end = line_starts[line] - 1 if line < len(line_starts) else len(text)
        if text[end - 1:end] == "\r":
            end -= 1
        first, last = alert["Span"]  # one-based rune columns, last inclusive
        s, e = start + first - 1, start + last
        # tq-mutant M-138 skip-the-branch assumes=A-38 killed-by=test_unplaceable_vale_alerts_keep_their_coordinates_and_the_rest_of_the_report
        # | if False:
        if not start <= s < e <= end:
            yield None, "Vale's columns are outside its reported line."
            continue
        block = blocks.get(start)
        if block is None or not block[2]:
            yield None, "Vale's reported line has no established Markdown block context."
            continue
        block_start, block_end, _ = block
        if block_start not in unlinted:
            unlinted[block_start] = unlinted_ranges(text, block_start, block_end)
        # tq-mutant M-146 wrong-fallback assumes=A-46 killed-by=test_vale_leaves_alerts_with_misleading_source_copies_unplaced
        # | ranges = unlinted_ranges(text, start, end) or []
        ranges = unlinted[block_start]
        if ranges is None:
            yield None, "Vale's reported block has unresolved inline delimiters."
            continue

        def excluded(left, right):
            return next((kind for a, b, kind in ranges if left < b and a < right), None)

        match = alert["Match"]
        if (s, e) == (start, end) and text[s:e] != match:
            # tq-mutant M-114 skip-the-branch assumes=A-14 killed-by=test_vale_whole_line_does_not_reuse_an_exact_occurrence
            # | if False:
            if repetitions[line, alert["Check"], match] > 1:
                yield None, "Vale reported this match more than once on the line."
            else:
                yield place_whole_line_alert(text, match, start, end, excluded)
            continue
        blocked_by = excluded(s, e)
        # tq-mutant M-128 skip-the-branch assumes=A-28 killed-by=test_vale_alert_maps_to_the_prose_occurrence_not_code_or_an_attribute,test_a_vale_alert_with_no_linted_occurrence_is_unplaced
        # | if False:
        if blocked_by:
            yield None, f"Vale's columns touch excluded Markdown ({blocked_by})."
        elif text[s:e] != match:
            yield None, "Vale's columns do not match the literal source text."
        elif not has_vale_word_edges(text, s, e):
            yield None, "Vale's columns cut through a word or identifier."
        else:
            yield (s, e), None


def check_vale(analysis):
    executable = shutil.which("vale")
    if executable is None:
        raise StartupError("vale is not on PATH; install Vale to run copy-lint")
    config = DATA / "vale" / ".vale.ini"
    routes = read_json(DATA / "vale-routes.json", "Vale route table", bundled=True)
    if not config.is_file():
        raise StartupError(f"cannot read bundled Vale config {config}")
    with tempfile.TemporaryDirectory() as directory:
        draft = Path(directory) / "draft.md"
        draft.write_bytes(analysis.source)
        try:
            version = subprocess.run([executable, "--version"], capture_output=True, text=True,
                                     encoding="utf-8", timeout=60, cwd=directory)
            run = subprocess.run(
                [executable, "--config", str(config), "--output=JSON", "--no-exit", str(draft)],
                capture_output=True, text=True, encoding="utf-8", timeout=120, cwd=directory)
        except (OSError, subprocess.TimeoutExpired) as error:
            raise StartupError(f"cannot run vale at {executable}: {error}")
    if run.returncode != 0:
        raise StartupError(f"vale exited {run.returncode}: {(run.stderr or run.stdout).strip()}")
    try:
        alerts = next(iter(json.loads(run.stdout or "{}").values()), [])
    except (ValueError, AttributeError) as error:
        raise StartupError(f"vale printed output copy-lint cannot read: {error}")
    for alert in alerts:
        if alert["Check"] not in routes:
            raise StartupError(f"bundled Vale rule {alert['Check']} has no skill route in vale-routes.json")
    rows = []
    # tq-mutant M-108 skip-the-branch assumes=A-08 killed-by=test_vale_runs_and_routes_its_matches_to_each_skill
    # | for alert, (span, reason) in [x for x in zip(alerts, place_vale_alerts(analysis, alerts)) if not x[0]["Check"].startswith("WritingCopy")]:
    for alert, (span, reason) in zip(alerts, place_vale_alerts(analysis, alerts)):
        check = alert["Check"]
        row = {
            "type": "vale", "evidence": f"vale:{check}", "bound": None, "severity": "advice",
            "rule": routes[check], "suggestion": alert["Message"], "placed": span is not None,
        }
        if span is None:
            # tq-mutant M-133 wrong-fallback assumes=A-33 killed-by=test_unplaceable_vale_alerts_keep_their_coordinates_and_the_rest_of_the_report,test_vale_alerts_survive_inline_syntax_the_mapper_may_not_understand
            # | raise StartupError("cannot place Vale alert")
            row["span"] = None
            row["text"] = alert["Match"]
            row["line"] = alert["Line"]
            # tq-mutant M-134 wrong-constant assumes=A-34 killed-by=test_unplaceable_vale_alerts_keep_their_coordinates_and_the_rest_of_the_report
            # | row["column"] = 1
            row["column"] = alert["Span"][0]
            row["reason"] = reason
        else:
            row["span"] = analysis.span_of(*span)
            row["text"] = analysis.slice(*span)
        rows.append(row)
    name = version.stdout.strip().rsplit(" ", 1)[-1] if version.returncode == 0 else None
    return rows, {"status": "ran", "version": name}


# ---------------------------------------------------------------- main

def read_draft(path):
    try:
        source = Path(path).read_bytes()
        source.decode("utf-8")
    except (OSError, UnicodeDecodeError) as error:
        raise StartupError(f"cannot read draft {path}: {error}")
    return source


def build_report(args):
    # Bounds are checked before the draft, so a bad tuning file fails the same way for every draft.
    # tq-mutant M-122 order assumes=A-22 killed-by=test_a_bounds_file_with_a_non_finite_number_fails_before_the_draft_is_read
    # | source = read_draft(args.draft)
    # | if args.bounds is None:
    if args.bounds is None:
        # tq-mutant M-112 wrong-constant assumes=A-12 killed-by=test_omitting_bounds_uses_the_shipped_untuned_defaults
        # | bounds = load_bounds(DATA / "bounds.json", bundled=True) | {"status": "provisional"}
        bounds = load_bounds(DATA / "bounds.json", bundled=True)
    else:
        # tq-mutant M-107 wrong-fallback assumes=A-07 killed-by=test_missing_explicit_bounds_fails_with_the_path_in_stderr
        # | bounds = load_bounds(args.bounds if Path(args.bounds).is_file() else DATA / "bounds.json", bundled=False)
        bounds = load_bounds(args.bounds, bundled=False)
    source = read_draft(args.draft)
    glossary = read_glossary(args.glossary)
    analysis = Analysis(source)
    findings, checks = check_bounds(analysis, bounds)
    context, checks["context"] = check_context(analysis, glossary)
    figurative, checks["figurative"] = check_figurative(analysis)
    vale, checks["vale"] = check_vale(analysis)
    checks["detector"] = {"status": "not_run"}
    findings += context + figurative + vale
    kinds = {"bound": 0, "vale": 1, "context": 2, "figurative": 3}
    findings.sort(key=lambda f: (False, f["span"]["start"], f["span"]["end"], kinds[f["type"]])
                  if f["span"] is not None else (True,))
    return {
        "schema_version": SCHEMA_VERSION,
        "profile": args.profile,
        "audience": args.audience,
        "offset_unit": "utf8_byte",
        "source_sha256": hashlib.sha256(source).hexdigest(),
        "bounds_version": bounds["version"],
        "bounds_status": bounds["status"],
        "checks": checks,
        "findings": findings,
    }


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Measure a Markdown draft and route the evidence to the owner's writing rules.",
        epilog="Unplaced Vale alerts keep their reported line and column in the JSON report. "
               "Input errors or a missing or failing Vale setup exit 2.",
    )
    parser.add_argument("--profile", required=True, help="copy profile, such as public-release-note")
    parser.add_argument("--audience", required=True, help="the one reader the draft is for")
    parser.add_argument("--glossary", help="JSON object of terms this audience already knows")
    parser.add_argument("--bounds", help="bounds JSON replacing the bundled defaults")
    parser.add_argument("draft", help="Markdown file to check")
    args = parser.parse_args(argv)
    try:
        report = build_report(args)
    except StartupError as error:
        print(f"copy-lint: {error}", file=sys.stderr)
        return 2
    sys.stdout.buffer.write((json.dumps(report, ensure_ascii=False, indent=2) + "\n").encode("utf-8"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
