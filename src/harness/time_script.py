# ==============================================================================
# File: time_script.py
# Description: Estimates how long a narration script takes to say. Every
#   section heading carries the seconds it is allowed, so a section that runs
#   over is found on paper rather than in the edit. Block quotes, comments and
#   stage directions in square brackets are notes and are not counted.
# Usage: python -m src.harness.time_script entry/script.md
#        python -m src.harness.time_script entry/script.md --wpm 130
# Tech Stack: Python 3.10+, standard library only
# ==============================================================================

from __future__ import annotations

import argparse
import re
import sys
from dataclasses import dataclass
from pathlib import Path

LIMIT = 15 * 60
WPM = 140
HEADING = re.compile(r"^##\s+(.*?)\s*\((\d+)\s*s\)\s*$")
# A direction may wrap onto the next line but not past the end of a paragraph,
# so a bracket nobody closed cannot swallow the rest of the script.
DIRECTION = re.compile(r"\[(?:[^\]\n]|\n(?!\s*\n))*\]")


@dataclass(frozen=True)
class Section:
    title: str
    allowed: int
    words: int

    def seconds(self, wpm: float) -> float:
        return self.words * 60 / wpm


def spoken(line: str) -> int:
    """Words in a line, counting don't and 3.14 as one each."""
    return len(re.findall(r"[^\W_]+(?:['’.\-][^\W_]+)*", line))


def read(text: str) -> list[Section]:
    text = re.sub(r"<!--.*?-->", "", text, flags=re.S)
    text = DIRECTION.sub(" ", text)
    sections, title, allowed, words = [], None, 0, 0
    for line in text.splitlines():
        m = HEADING.match(line)
        if m or line.startswith("## "):
            if title is not None:
                sections.append(Section(title, allowed, words))
            if not m:
                raise ValueError(f"no time on this heading: {line.strip()}")
            title, allowed, words = m.group(1), int(m.group(2)), 0
        elif not line.lstrip().startswith((">", "#")):
            count = spoken(line)
            if count and title is None:
                raise ValueError("there are words before the first timed "
                                 f"heading: {line.strip()[:50]}")
            words += count
    if title is not None:
        sections.append(Section(title, allowed, words))
    if not sections:
        raise ValueError("no timed sections found")
    return sections


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description="Time a narration script.")
    parser.add_argument("script", nargs="?", default="entry/script.md", type=Path)
    parser.add_argument("--wpm", type=float, default=WPM,
                        help=f"words said in a minute, {WPM} unless given")
    args = parser.parse_args(argv)
    wpm = args.wpm
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    try:
        if not wpm > 0:
            raise ValueError("the speaking rate has to be positive")
        sections = read(args.script.read_text(encoding="utf-8-sig"))
    except (OSError, ValueError) as err:
        print(f"unreadable: {err}", file=sys.stderr)
        return 2
    over = 0
    for s in sections:
        late = s.seconds(wpm) > s.allowed
        over += late
        print(f"  {s.title:24} {s.words:5} words {s.seconds(wpm):5.0f} s of "
              f"{s.allowed:4} s{'   over' if late else ''}")
    said = sum(s.seconds(wpm) for s in sections)
    planned = sum(s.allowed for s in sections)
    print(f"\n{said:.0f} s spoken at {wpm:.0f} words a minute, "
          f"{planned} s planned, {LIMIT} s allowed")
    return 1 if over or said > LIMIT or planned > LIMIT else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
