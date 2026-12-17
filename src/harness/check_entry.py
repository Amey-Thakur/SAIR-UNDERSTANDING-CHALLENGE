# ==============================================================================
# File: check_entry.py
# Description: Reads the entry folder and says whether it could be submitted.
#   Each finding names where its rule comes from: "published" is a rule the
#   organisers state, "house" is one this repository adds. Anything that cannot
#   be measured is reported as missing rather than assumed to be fine. The exit
#   code is the interface: 0 ready, 1 not ready, 2 unreadable.
# Usage: python -m src.harness.check_entry entry
#        python -m src.harness.check_entry entry --draft
# Tech Stack: Python 3.10+, pypdf to count the pages of a finished report
# ==============================================================================

from __future__ import annotations

import argparse
import json
import math
import re
import struct
import sys
from dataclasses import dataclass
from datetime import date
from pathlib import Path

MAX_VIDEO_SECONDS = 15 * 60
MAX_REPORT_PAGES = 10
MAX_TEAM = 4
SELECTION = (date(2027, 1, 10), date(2027, 1, 20))
REACHED = ("answered", "special case", "evidence")
MIN_SEARCHES = 5
PLACEHOLDER = "TODO"


@dataclass(frozen=True)
class Finding:
    state: str      # "ok", "missing" or "broken"
    rule: str       # "published" or "house"
    text: str


REMUX = ("the video does not state its full length in its header; rewrite it "
         "with: ffmpeg -i in.mp4 -c copy -movflags +faststart out.mp4")


def video_seconds(path: Path) -> float:
    """Length of an MP4 or MOV, read from its movie header.

    Boxes are walked by size, so a file of any length is measured without
    being loaded. A fragmented file keeps most of its running time outside the
    movie header, so it is refused instead of being measured as too short."""
    size = path.stat().st_size
    with path.open("rb") as f:
        def boxes(start, end):
            at = start
            while at + 8 <= end:
                f.seek(at)
                length, kind = struct.unpack(">I4s", f.read(8))
                head = 8
                if length == 1:
                    length, head = struct.unpack(">Q", f.read(8))[0], 16
                elif length == 0:
                    length = end - at
                if length < head:
                    raise ValueError("damaged video container")
                yield kind, at + head, min(at + length, end)
                at += length

        found = list(boxes(0, size))
        if any(kind == b"moof" for kind, _, _ in found):
            raise ValueError(REMUX)
        for kind, start, end in found:
            if kind != b"moov":
                continue
            for inner, s, _ in boxes(start, end):
                if inner != b"mvhd":
                    continue
                f.seek(s)
                version = f.read(4)[0]
                if version == 1:
                    f.read(16)
                    scale, length = struct.unpack(">IQ", f.read(12))
                    unknown = 2 ** 64 - 1
                else:
                    f.read(8)
                    scale, length = struct.unpack(">II", f.read(8))
                    unknown = 2 ** 32 - 1
                if not scale or length in (0, unknown):
                    raise ValueError(REMUX)
                return length / scale
    raise ValueError("no movie header found; is this an MP4 or a MOV?")


def report_pages(path: Path) -> int:
    try:
        from pypdf import PdfReader
        from pypdf.errors import PyPdfError
    except ImportError as err:
        raise RuntimeError("counting pages needs pypdf: pip install pypdf") from err
    try:
        return len(PdfReader(str(path)).pages)
    except PyPdfError as err:
        raise ValueError(f"cannot read {path.name}: {err}") from err


def unwritten(folder: Path) -> int:
    """Passages still marked todo, in every source file of the report. Text
    after a comment sign is not part of the report and is ignored."""
    total = 0
    for path in sorted(folder.rglob("*.tex")):
        text = re.sub(r"(?<!\\)((?:\\\\)*)%.*", r"\1",
                      path.read_text(encoding="utf-8"))
        total += len(re.findall(r"\\todo\s*\{", text))
    return total


def declared(text: str) -> bool:
    """Whether the tools statement says something: a table with at least one
    row, every cell filled, and no placeholder left in any of them."""
    rows, inside = [], False
    for line in text.splitlines():
        line = line.strip()
        if not line.startswith("|"):
            inside = False
        elif re.fullmatch(r"[|:\-\s]+", line) and "-" in line:
            inside = True
        elif inside:
            rows.append([c.strip() for c in line.strip("|").split("|")])
    return bool(rows) and all(c and c != PLACEHOLDER for r in rows for c in r)


def lean_code(text: str) -> str:
    """Lean source with its comments and strings removed, so that a comment
    which mentions a gap is not mistaken for one. Block comments nest."""
    out, i, depth = [], 0, 0
    while i < len(text):
        two = text[i:i + 2]
        if two == "/-":
            depth, i = depth + 1, i + 2
        elif depth:
            depth, i = (depth - 1, i + 2) if two == "-/" else (depth, i + 1)
        elif two == "--":
            end = text.find("\n", i)
            i = len(text) if end < 0 else end
        elif (char := re.compile(r"'(?:\\.|[^\\'])'").match(text, i)):
            i = char.end()      # a quoted character, which may be a quote mark
            out.append(" ")
        elif text[i] == '"':
            i += 1
            while i < len(text) and text[i] != '"':
                i += 2 if text[i] == "\\" else 1
            i += 1
            out.append(" ")
        else:
            out.append(text[i])
            i += 1
    return "".join(out)


GAPS = re.compile(r"\b(sorry|admit|sorryAx|axiom)\b")


def lean_files(path: Path) -> list[Path]:
    """The entry's own files. What Lake downloads belongs to other people."""
    if path.is_file():
        return [path] if path.suffix == ".lean" else []
    return sorted(p for p in path.rglob("*.lean")
                  if ".lake" not in p.relative_to(path).parts)


def searches(text: str) -> int:
    """Rows of the novelty log that carry a date, which is what makes a row a
    search somebody did rather than a search somebody meant to do."""
    return len(re.findall(r"^\|\s*\d{4}-\d{2}-\d{2}\s*\|", text, re.M))


def _filled(value) -> bool:
    return isinstance(value, str) and bool(value.strip()) and PLACEHOLDER not in value


def check(folder: Path) -> list[Finding]:
    out: list[Finding] = []

    def say(state, rule, text):
        out.append(Finding(state, rule, text))

    entry = json.loads((folder / "entry.json").read_text(encoding="utf-8"))

    members = entry["team"]["members"]
    if not members:
        say("missing", "published", "nobody is listed on the team")
    elif len(members) > MAX_TEAM:
        say("broken", "published", f"{len(members)} members, and {MAX_TEAM} is the limit")
    else:
        say("ok", "published", f"team of {len(members)}, limit {MAX_TEAM}")

    problem = entry["problem"]
    if not problem["id"]:
        say("missing", "published", "no problem is selected")
    elif not problem["selected_on"]:
        say("missing", "house", "the selection date is not recorded")
    else:
        when = date.fromisoformat(problem["selected_on"])
        inside = SELECTION[0] <= when <= SELECTION[1]
        say("ok" if inside else "broken", "published",
            f"problem {problem['id']} selected on {when}"
            + ("" if inside else ", outside the selection window"))

    for key, what in (("key_idea", "the key idea"),
                      ("hardest_step", "why the hardest step works")):
        done = _filled(entry["understand"][key])
        say("ok" if done else "missing", "published",
            what + (" is stated" if done else " is not stated"))

    discover = entry["discover"]
    done = _filled(discover["question"])
    say("ok" if done else "missing", "published",
        "the question is stated" if done else "no question is stated")
    reached = discover["reached"]
    if reached is None:
        say("missing", "published", "how far the question was taken is not recorded")
    elif reached not in REACHED:
        say("broken", "published", f"{reached!r} is not one of: {', '.join(REACHED)}")
    else:
        say("ok", "published", f"the question was taken as far as: {reached}")
    done = _filled(discover["new_because"])
    say("ok" if done else "missing", "published",
        "what is new is stated" if done else "what is new is not stated")

    log = folder / "novelty.md"
    count = searches(log.read_text(encoding="utf-8")) if log.exists() else 0
    say("ok" if count >= MIN_SEARCHES else "missing", "house",
        f"{count} dated searches in the novelty log, {MIN_SEARCHES} wanted")

    video = entry["video"]
    if not video["file"]:
        say("missing", "published", "no video")
    else:
        path = folder / video["file"]
        if not path.exists():
            say("missing", "published", f"{video['file']} is not here to measure")
        else:
            seconds = video_seconds(path)
            fits = seconds <= MAX_VIDEO_SECONDS
            shown = math.ceil(seconds)
            say("ok" if fits else "broken", "published",
                f"video runs {shown // 60}:{shown % 60:02d}, limit 15:00")
    voice = video["narrated_by_the_team"]
    if voice is None:
        say("missing", "published", "who narrates the video is not recorded")
    else:
        say("ok" if voice is True else "broken", "published",
            "narrated by the team" if voice is True
            else "the narration has to be in the team's own voices")

    report = entry["report"]
    source = folder / report["source"]
    if not source.exists():
        say("missing", "published", f"{report['source']} is not here")
    else:
        left = unwritten(source.parent)
        say("missing" if left else "ok", "house",
            f"{left} unwritten passages in the report" if left
            else "the report has no unwritten passages")
    pdf = folder / report["pdf"]
    if not pdf.exists():
        say("missing", "published", "the report has not been built")
    else:
        pages = report_pages(pdf)
        say("ok" if pages <= MAX_REPORT_PAGES else "broken", "published",
            f"report is {pages} pages, limit {MAX_REPORT_PAGES}")
        newest = max((p.stat().st_mtime for p in source.parent.rglob("*.tex")),
                     default=0)
        if newest > pdf.stat().st_mtime:
            say("missing", "house", "the PDF is older than its source")

    tools = folder / "tools-used.md"
    done = tools.exists() and declared(tools.read_text(encoding="utf-8"))
    say("ok" if done else "missing", "published",
        "the use of AI and other tools is declared" if done
        else "the use of AI and other tools is not declared yet")

    lean = entry["lean"]["path"]
    if lean is None:
        say("ok", "published", "no Lean formalization, which is allowed")
    else:
        files = lean_files(folder / lean)
        holes = [p.name for p in files
                 if GAPS.search(lean_code(p.read_text(encoding="utf-8")))]
        if not files:
            say("broken", "house", f"{lean} holds no Lean files")
        elif holes:
            say("broken", "house", "something is assumed in " + ", ".join(holes))
        else:
            say("ok", "house", f"{len(files)} Lean files, with no sorry, admit "
                "or axiom in them")
    return out


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description="Check an entry.")
    parser.add_argument("folder", nargs="?", default="entry", type=Path)
    parser.add_argument("--draft", action="store_true",
                        help="fail only on a broken rule, not on missing work")
    args = parser.parse_args(argv)
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    try:
        found = check(args.folder)
    except (OSError, ValueError, KeyError, TypeError, RuntimeError,
            struct.error) as err:
        print(f"unreadable: {type(err).__name__}: {err}", file=sys.stderr)
        return 2
    for f in found:
        print(f"  {f.state:8} {f.rule:10} {f.text}")
    broken = sum(f.state == "broken" for f in found)
    missing = sum(f.state == "missing" for f in found)
    print(f"\n{broken} broken, {missing} missing, "
          f"{len(found) - broken - missing} in order")
    if broken:
        return 1
    if missing and not args.draft:
        return 1
    print("no rule is broken so far" if missing else "ready to submit")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
