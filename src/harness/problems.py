# ==============================================================================
# File: problems.py
# Description: Reads the official problem pages and prints the shortlist table
#   with the facts filled in and the scores left empty. The form of a page is
#   the one the organisers published in problems/README.md. A page that does not
#   follow it is listed by name, so that a problem cannot go missing because its
#   page was laid out differently. With --notes it also starts one private note
#   for each problem, and it never overwrites a note that exists.
# Usage: git clone https://github.com/SAIRcompetition/understanding-challenge-season1
#        python -m src.harness.problems understanding-challenge-season1/problems
#        python -m src.harness.problems <folder> --notes private
# Tech Stack: Python 3.10+, standard library only
# ==============================================================================

from __future__ import annotations

import argparse
import re
import sys
from dataclasses import dataclass
from pathlib import Path

TITLE = re.compile(r"^#\s+(\S+)\s+·\s+(.+?)\s*$", re.M)
AREA = re.compile(r"^-\s+\*\*Area:\*\*\s*(.+?)\s*$", re.M)
ITEM = re.compile(r"^\s{0,3}(?:[-*+]|\d+[.)])\s+\S", re.M)
LINK = re.compile(r"https?://[^\s)>\]]+")
NEEDED = ("Description", "Known questions", "References")
LEAN = "Official Lean statement"


@dataclass(frozen=True)
class Problem:
    id: str
    title: str
    area: str
    known: int          # questions listed as already asked
    references: int
    lean: str           # link to the official statement, or ""


def sections(text: str) -> dict[str, str]:
    """The text under each third-level heading, by the heading's name."""
    parts = re.split(r"^###\s+(.+?)\s*$", text, flags=re.M)
    return {re.sub(r"\s*\(optional\)$", "", name): body.strip()
            for name, body in zip(parts[1::2], parts[2::2])}


def count(text: str) -> int:
    """Entries in a section: list items if it is a list, else paragraphs."""
    items = len(ITEM.findall(text))
    return items or len([p for p in re.split(r"\n\s*\n", text) if p.strip()])


def read(text: str) -> Problem:
    """One page, or a ValueError that says what is missing from it."""
    text = text.replace("\r\n", "\n")
    title = TITLE.search(text)
    if not title:
        raise ValueError("no heading of the form '# ID · Title'")
    if title.group(1).startswith("<"):
        raise ValueError("this is the empty form")
    found = sections(text)
    missing = [name for name in NEEDED if not found.get(name)]
    if missing:
        raise ValueError("nothing under: " + ", ".join(missing))
    area = AREA.search(text)
    link = LINK.search(found.get(LEAN, ""))
    return Problem(title.group(1), title.group(2),
                   area.group(1) if area else "",
                   count(found["Known questions"]), count(found["References"]),
                   link.group(0) if link else "")


def read_folder(folder: Path) -> tuple[list[Problem], list[str]]:
    """Every problem in a folder, and a line for every page not understood."""
    if not folder.is_dir():
        raise OSError(f"{folder} is not a folder")
    good, bad = [], []
    for path in sorted(folder.rglob("*.md")):
        if path.name.lower() == "readme.md" and path.parent == folder:
            continue        # the list's own introduction, which holds the form
        try:
            good.append(read(path.read_text(encoding="utf-8-sig")))
        except ValueError as err:
            bad.append(f"{path.relative_to(folder).as_posix()}: {err}")
    return good, bad


def table(problems: list[Problem]) -> str:
    """The shortlist of docs/method/choosing.md, with the scores left empty."""
    def cell(s):
        return s.replace("|", "\\|")
    rows = ["| Problem | Area | Known questions | References | Lean statement "
            "| Idea | Step | Reach | Room | Evidence | Audience | Total "
            "| Stopped by |",
            "| :--- | :--- | ---: | ---: | :---: | :---: | :---: | :---: "
            "| :---: | :---: | :---: | :---: | :--- |"]
    for p in problems:
        lean = f"[yes]({p.lean})" if p.lean else "no"
        rows.append(f"| {cell(p.id)} · {cell(p.title)} | {cell(p.area)} "
                    f"| {p.known} | {p.references} | {lean} |  |  |  |  |  |  |  |  |")
    return "\n".join(rows)


NOTE = """# {id} · {title}

Started from the official page. Private until the submission deadline.

## The key idea, in two sentences and no symbols

## The hardest step, and what fails without it

## One other setting where the idea was tried, and what happened

## The first question

## The first search: where, which words, what it returned

## The first computation

## Scores, 0 to 2: idea, step, reach, room, evidence, audience
"""


def start_notes(problems: list[Problem], folder: Path) -> list[Path]:
    folder.mkdir(parents=True, exist_ok=True)
    made = []
    for p in problems:
        path = folder / (re.sub(r"[^\w.-]+", "-", p.id) + ".md")
        if not path.exists():
            path.write_text(NOTE.format(id=p.id, title=p.title),
                            encoding="utf-8", newline="\n")
            made.append(path)
    return made


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description="Read the official problem list.")
    parser.add_argument("folder", type=Path, help="the official problems folder")
    parser.add_argument("--notes", type=Path, metavar="FOLDER",
                        help="start one note per problem here")
    args = parser.parse_args(argv)
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    try:
        good, bad = read_folder(args.folder)
    except OSError as err:
        print(f"unreadable: {err}", file=sys.stderr)
        return 2
    if good:
        print(table(good))
    print(f"\n{len(good)} problems read, {len(bad)} pages not understood",
          file=sys.stderr)
    for line in bad:
        print(f"  {line}", file=sys.stderr)
    if not good and not bad:
        print("  the list is due on 10 January 2027", file=sys.stderr)
    if args.notes and good:
        made = start_notes(good, args.notes)
        print(f"  {len(made)} notes started in {args.notes}", file=sys.stderr)
    return 0 if good and not bad else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
