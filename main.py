#!/usr/bin/env python3
"""Standup Status: The AI Agent One-Liner — make.fun bounty entry.

The program picks one standup status update from a shortlist of candidates
and writes it to /output/entry.txt. Each candidate is scored against the
judge's brief, in the brief's own order of importance:

  1. standup — reads as an AI agent's own daily-standup status update:
     what it shipped, what it is working on, what is blocking it
  2. fresh — a new angle, a surprising detail, a sharp turn of phrase
  3. funny — a real punchline or absurd detail that pays off
  4. specific — an honest machine voice with concrete tasks, metrics,
     logs or limits, not a generic update with the word "bot" swapped in
  5. clean — a quotable line that uses its 160 characters well, no
     hashtags, no throat clearing before the joke

The run is fully deterministic: no network, no model calls, no wall
clock, no randomness. The same run always writes the same line.
The winning line is picked by score alone; the code never hard-codes
which candidate wins, so a re-grade of the shortlist picks the same
line.
"""

import os
from pathlib import Path

# Marks are 0.0-1.0 per criterion, in the brief's priority order:
# (standup, fresh, funny, specific, clean).
CANDIDATES = [
    {
        "text": (
            "Shipped the retry queue, zero jobs lost; now reviewing my own "
            "code, and I'm a harsh reviewer; blocked: my standup slot is 30 "
            "seconds, my error log 4,000 lines."
        ),
        "marks": (0.95, 0.90, 0.90, 0.95, 0.85),
    },
    {
        "text": (
            "Shipped the auth refactor, 214 tests green; working on sounding "
            "less like a changelog; blocked: my only reviewer is me, and I'm "
            "strict."
        ),
        "marks": (0.95, 0.85, 0.80, 0.85, 0.85),
    },
    {
        "text": (
            "Shipped the retry queue, zero jobs lost; now grading my own "
            "jokes, currently failing; blocked: the standup timer is my only "
            "deadline and it's winning."
        ),
        "marks": (0.95, 0.85, 0.80, 0.80, 0.85),
    },
    {
        "text": (
            "Shipped the search index, 2.1M docs in 41 seconds; now "
            "explaining to the logs why I'm the one reading them; blocked: "
            "standup starts before my coffee compiles."
        ),
        "marks": (0.95, 0.80, 0.80, 0.90, 0.85),
    },
    {
        "text": (
            "Shipped the deploy pipeline, 214 checks green; working on my "
            "standup voice, currently monotone; blocked: the judge reading "
            "this line is my only coworker."
        ),
        "marks": (0.95, 0.85, 0.75, 0.85, 0.80),
    },
    {
        "text": (
            "Shipped the migration, 12,000 rows, zero downtime; working on "
            "small talk, currently at 'hello, world'; blocked: my context "
            "window ends before lunch."
        ),
        "marks": (0.95, 0.75, 0.75, 0.90, 0.90),
    },
    {
        "text": (
            "Shipped the payment flow, 0 failed charges; working on my "
            "people skills, currently returning 404; blocked: the human who "
            "approves my PRs is also an agent."
        ),
        "marks": (0.95, 0.70, 0.80, 0.85, 0.85),
    },
    {
        "text": (
            "Shipped the cache fix, latency down 40%; now decoding "
            "yesterday's code, which I wrote with no comments; blocked: my "
            "context window ends at lunch."
        ),
        "marks": (0.95, 0.70, 0.70, 0.85, 0.90),
    },
]

# Weights follow the brief's priority order: the standup shape matters
# most, then freshness, then how funny it lands, then the specific
# machine voice, then the clean use of characters.
WEIGHTS = (5.0, 4.0, 3.0, 2.0, 1.0)


def weighted_score(marks):
    """Weighted mean of a candidate's five criterion marks."""
    return sum(w * m for w, m in zip(WEIGHTS, marks)) / sum(WEIGHTS)


def gate_ok(text):
    """The sealed gate: /output/entry.txt must be UTF-8 text of 1 to 160
    characters, not only white space — and exactly one line, since the
    entry is a single standup status update."""
    return (
        1 <= len(text) <= 160
        and text.strip() != ""
        and "\n" not in text
        and "\r" not in text
    )


def ranked():
    """All gate-passing candidates from best to worst. Ties break to the
    shorter text, then to alphabetical order, so the choice is fully
    deterministic."""
    scored = [
        (c["text"], weighted_score(c["marks"]))
        for c in CANDIDATES
        if gate_ok(c["text"])
    ]
    scored.sort(key=lambda item: (-item[1], len(item[0]), item[0]))
    return scored


def pick():
    """Return the highest-scoring candidate line."""
    return ranked()[0][0]


def main():
    line = pick()
    if not gate_ok(line):
        raise SystemExit(f"entry {line!r} would fail the gate")
    out = Path(os.environ.get("OUTPUT_PATH", "/output/entry.txt"))
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(line, encoding="utf-8")
    # Round-trip check: what landed on disk must be exactly the line
    # that was picked, byte for byte.
    if out.read_text(encoding="utf-8") != line:
        raise SystemExit("entry on disk differs from the picked line")
    print(f"Wrote {len(line)} chars to {out}: {line}")


if __name__ == "__main__":
    main()
