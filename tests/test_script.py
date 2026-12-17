# ==============================================================================
# File: test_script.py
# Description: The narration timer counts what is said and nothing else.
# Usage: python -m pytest tests -q
# Tech Stack: Python 3.10+, pytest
# ==============================================================================

from pathlib import Path

import pytest

from src.harness import time_script as ts

ROOT = Path(__file__).resolve().parent.parent


def test_only_spoken_words_are_counted():
    text = ("# Title\n\n## Opening (60 s)\n\n> a note to self\n\n"
            "[show the square] Four triangles don't move.\n"
            "<!-- and a\ncomment -->\n")
    (section,) = ts.read(text)
    assert (section.title, section.allowed, section.words) == ("Opening", 60, 4)


def test_a_direction_may_wrap_onto_the_next_line():
    (section,) = ts.read("## A (60 s)\n\n[Show the square and move the three\n"
                         "triangles to the corners.] Look.\n")
    assert section.words == 1


def test_a_bracket_nobody_closed_hides_nothing():
    (section,) = ts.read("## A (60 s)\n\n[ one two\n\nthree four ]\n")
    assert section.words == 4


def test_words_before_the_first_timed_heading_are_refused():
    with pytest.raises(ValueError):
        ts.read("Spoken too early.\n\n## A (60 s)\n\nHello.\n")


def test_a_heading_without_a_time_is_refused():
    with pytest.raises(ValueError):
        ts.read("## Opening\n\nHello.\n")


def run(tmp_path, text, *args):
    p = tmp_path / "s.md"
    p.write_text(text, encoding="utf-8")
    return ts.main([str(p), *args])


def test_a_section_that_runs_over_is_refused(tmp_path):
    fits = "## A (60 s)\n\n" + "word " * 140
    assert run(tmp_path, fits) == 0
    assert run(tmp_path, fits + "word") == 1
    assert run(tmp_path, fits, "--wpm", "120") == 1


def test_a_plan_longer_than_the_limit_is_refused(tmp_path):
    assert run(tmp_path, "## A (900 s)\n\nHello.\n") == 0
    assert run(tmp_path, "## A (901 s)\n\nHello.\n") == 1


def test_the_script_named_is_the_script_timed(tmp_path):
    p = tmp_path / "talk.txt"
    p.write_text("## A (60 s)\n\n" + "word " * 4200, encoding="utf-8")
    assert ts.main([str(p)]) == 1
    p.write_text("## A (60 s)\n\n" + "word " * 100, encoding="utf-8")
    assert ts.main([str(p)]) == 0
    assert ts.main([str(p), "--wpm=70"]) == 1


def test_a_byte_order_mark_does_not_hide_the_first_section(tmp_path):
    p = tmp_path / "s.md"
    p.write_text("## A (60 s)\n\n" + "word " * 4200, encoding="utf-8-sig")
    assert ts.main([str(p)]) == 1


def test_a_speaking_rate_that_means_nothing_is_unreadable(tmp_path):
    assert run(tmp_path, "## A (60 s)\n\nHello.\n", "--wpm", "0") == 2


def test_the_template_in_this_repository_fits():
    assert ts.main([str(ROOT / "entry" / "script.md")]) == 0
