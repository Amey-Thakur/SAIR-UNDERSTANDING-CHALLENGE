# ==============================================================================
# File: test_entry.py
# Description: A checker is only worth running if it refuses things, so each
#   published limit is tested from the side that breaks it as well as the side
#   that meets it. The finished entry used here is invented, and is built fresh
#   in a temporary folder for every test.
# Usage: python -m pytest tests -q
# Tech Stack: Python 3.10+, pytest, pypdf
# ==============================================================================

import json
import os
import struct
from pathlib import Path

import pytest
from pypdf import PdfWriter

from src.harness import check_entry as ce

ROOT = Path(__file__).resolve().parent.parent


def mp4(seconds, version=0, scale=1000):
    """The smallest file with a real movie header of the given length."""
    ticks = round(seconds * scale)
    if version:
        body = bytes([1, 0, 0, 0]) + struct.pack(">QQIQ", 0, 0, scale, ticks)
    else:
        body = bytes(4) + struct.pack(">IIII", 0, 0, scale, ticks)
    body += bytes(80)
    mvhd = struct.pack(">I4s", len(body) + 8, b"mvhd") + body
    moov = struct.pack(">I4s", len(mvhd) + 8, b"moov") + mvhd
    media = struct.pack(">I4s", 40, b"mdat") + bytes(32)
    return struct.pack(">I4s", 16, b"ftyp") + b"isom" + bytes(4) + media + moov


def pdf(path, pages):
    w = PdfWriter()
    for _ in range(pages):
        w.add_blank_page(width=612, height=792)
    with open(path, "wb") as f:
        w.write(f)


TOOLS = ("| Tool | Use | Check |\n| :--- | :--- | :--- |\n"
         "| An editor | Drafting; a search for TODO markers | Read through |\n")


@pytest.fixture
def done(tmp_path):
    entry = {
        "team": {"name": "X", "number": "Y", "members": ["One"]},
        "problem": {"id": "P1", "title": "T", "selected_on": "2027-01-15"},
        "understand": {"key_idea": "an idea", "hardest_step": "a step"},
        "discover": {"question": "a question", "reached": "evidence",
                     "new_because": "a reason"},
        "video": {"file": "talk.mp4", "narrated_by_the_team": True},
        "report": {"source": "main.tex", "pdf": "main.pdf"},
        "lean": {"path": None},
    }
    (tmp_path / "talk.mp4").write_bytes(mp4(899))
    (tmp_path / "main.tex").write_text("finished", encoding="utf-8")
    pdf(tmp_path / "main.pdf", 10)
    (tmp_path / "tools-used.md").write_text(TOOLS, encoding="utf-8")
    (tmp_path / "novelty.md").write_text(
        "\n".join(f"| 2027-02-0{i} | somewhere |" for i in range(1, 6)),
        encoding="utf-8")

    def save(change=None):
        if change:
            change(entry)
        (tmp_path / "entry.json").write_text(json.dumps(entry), encoding="utf-8")
        return tmp_path
    return save


def states(folder):
    return {f.state for f in ce.check(folder)}


def test_a_finished_entry_is_ready(done):
    folder = done()
    assert states(folder) == {"ok"}
    assert ce.main([str(folder)]) == 0


BREAKS = {
    "five people": lambda e: e["team"].update(members=list("abcde")),
    "chosen too late": lambda e: e["problem"].update(selected_on="2027-01-21"),
    "chosen too early": lambda e: e["problem"].update(selected_on="2027-01-09"),
    "synthetic voice": lambda e: e["video"].update(narrated_by_the_team=False),
    "unknown outcome": lambda e: e["discover"].update(reached="nearly"),
    "no Lean there": lambda e: e["lean"].update(path="lean"),
}


@pytest.mark.parametrize("name", BREAKS)
def test_a_broken_rule_is_refused_even_in_a_draft(done, name):
    folder = done(BREAKS[name])
    assert "broken" in states(folder)
    assert ce.main([str(folder), "--draft"]) == 1


def test_a_second_over_fifteen_minutes_is_refused(done):
    folder = done()
    (folder / "talk.mp4").write_bytes(mp4(900))
    assert ce.main([str(folder)]) == 0
    (folder / "talk.mp4").write_bytes(mp4(901))
    assert ce.main([str(folder)]) == 1


def test_a_length_over_the_limit_is_never_shown_as_the_limit(done):
    folder = done()
    (folder / "talk.mp4").write_bytes(mp4(900.4))
    said = [f.text for f in ce.check(folder) if f.state == "broken"]
    assert said == ["video runs 15:01, limit 15:00"]


FRAGMENT = struct.pack(">I4s", 16, b"moof") + bytes(8)


@pytest.mark.parametrize("data", [
    mp4(50) + FRAGMENT, mp4(0), mp4(0, version=1),
    mp4(2 ** 32 - 1, scale=1)], ids=["moof", "zero", "zero v1", "unknown"])
def test_a_video_that_hides_its_length_is_unreadable_not_short(done, data):
    folder = done()
    (folder / "talk.mp4").write_bytes(data)
    assert ce.main([str(folder), "--draft"]) == 2


def test_an_eleventh_page_is_refused(done):
    folder = done()
    pdf(folder / "main.pdf", 11)
    assert ce.main([str(folder)]) == 1


@pytest.mark.parametrize("data", [b"", b"plain text", b"%PDF-1.7\n1 0 obj\n"])
def test_a_damaged_report_is_unreadable(done, data):
    folder = done()
    (folder / "main.pdf").write_bytes(data)
    assert ce.main([str(folder)]) == 2


def test_a_report_built_before_its_source_changed_is_not_ready(done):
    folder = done()
    late = (folder / "main.pdf").stat().st_mtime + 60
    os.utime(folder / "main.tex", (late, late))
    assert ce.main([str(folder)]) == 1
    assert ce.main([str(folder), "--draft"]) == 0


def test_a_passage_left_in_an_included_file_is_found(done):
    folder = done()
    (folder / "body.tex").write_text("\\todo {say why}", encoding="utf-8")
    assert ce.unwritten(folder) == 1


def test_a_note_in_a_comment_is_not_an_unwritten_passage(done):
    folder = done()
    (folder / "main.tex").write_text(
        "half of it, 50\\% \\todo{a}\n% \\todo{b}\ndone % \\todo{c}\n",
        encoding="utf-8")
    assert ce.unwritten(folder) == 1


@pytest.mark.parametrize("text", [
    "", "declared", "| Tool | Use |\n| :--- | :--- |\n",
    "| Tool | Use |\n| :--- | :--- |\n| An editor | |\n",
    "| Tool | Use |\n| :--- | :--- |\n| An editor | Text |\n| TODO | TODO |\n"])
def test_a_tools_statement_that_says_nothing_is_not_one(text):
    assert not ce.declared(text)


@pytest.mark.parametrize("name,text", [
    ("main.tex", r"\todo{say why}"),
    ("tools-used.md", ""),
    ("novelty.md", "| 2027-02-01 | one search |")])
def test_unfinished_text_stops_a_submission_but_not_a_draft(done, name, text):
    folder = done()
    (folder / name).write_text(text, encoding="utf-8")
    assert ce.main([str(folder)]) == 1
    assert ce.main([str(folder), "--draft"]) == 0


@pytest.fixture
def proof(done):
    folder = done(lambda e: e["lean"].update(path="lean"))
    (folder / "lean").mkdir()

    def write(text):
        (folder / "lean" / "A.lean").write_text(text, encoding="utf-8")
        return folder
    return write


@pytest.mark.parametrize("text", [
    "theorem t : 1 = 1 := by sorry", "theorem t : 1 = 1 := by admit",
    "theorem t : 1 = 2 := sorryAx _", "axiom key : 1 = 2",
    "/- a /- nested -/ comment -/ theorem t : 1 = 2 := by sorry",
    "def q := '\"'\ntheorem t : 1 = 2 := by sorry\ndef r := '\"'"])
def test_an_assumption_in_a_lean_file_is_refused(proof, text):
    assert "broken" in states(proof(text))


@pytest.mark.parametrize("text", [
    "theorem t : 1 = 1 := rfl",
    "-- This file has no sorry.\ntheorem t : 1 = 1 := rfl",
    "/-- We admit only /- no sorry -/ whole numbers. -/\n"
    "theorem t : 1 = 1 := rfl",
    'def s := "sorry \\" sorry"\ntheorem t : 1 = 1 := rfl'])
def test_a_word_in_a_comment_or_a_string_is_not_a_gap(proof, text):
    assert states(proof(text)) == {"ok"}


def test_files_that_lake_downloaded_are_not_the_entry(proof):
    folder = proof("theorem t : 1 = 1 := rfl")
    other = folder / "lean" / ".lake" / "packages" / "B.lean"
    other.parent.mkdir(parents=True)
    other.write_text("theorem u : 1 = 2 := by sorry", encoding="utf-8")
    assert states(folder) == {"ok"}


def test_the_lean_path_may_name_one_file(done):
    folder = done(lambda e: e["lean"].update(path="A.lean"))
    (folder / "A.lean").write_text("theorem t : 1 = 1 := rfl", encoding="utf-8")
    assert states(folder) == {"ok"}


@pytest.mark.parametrize("version", [0, 1])
def test_the_length_of_a_video_is_read_from_its_header(tmp_path, version):
    p = tmp_path / "v.mp4"
    p.write_bytes(mp4(123.5, version))
    assert ce.video_seconds(p) == pytest.approx(123.5)


def test_a_file_that_is_not_a_video_is_unreadable_not_short(done):
    folder = done()
    (folder / "talk.mp4").write_bytes(b"this is not a video at all")
    assert ce.main([str(folder)]) == 2


def test_a_missing_folder_is_unreadable(tmp_path):
    assert ce.main([str(tmp_path / "nowhere")]) == 2


def test_the_entry_in_this_repository_breaks_no_rule():
    assert ce.main([str(ROOT / "entry"), "--draft"]) == 0
