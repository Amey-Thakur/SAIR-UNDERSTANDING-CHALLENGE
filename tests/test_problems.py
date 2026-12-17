# ==============================================================================
# File: test_problems.py
# Description: The reader of the official list is tested on the form the
#   organisers published, filled in with an invented problem, because the real
#   list does not exist yet. What matters most is that a page it cannot read is
#   named and not dropped.
# Usage: python -m pytest tests -q
# Tech Stack: Python 3.10+, pytest
# ==============================================================================

import pytest

from src.harness import problems as pr

PAGE = """# P07 · A theorem | with a bar

- **Area:** number theory, geometry

### Description

The result, stated precisely.

### Known questions

- Does it hold in higher dimension? Open.
- Is the constant sharp? Yes.

### References

1. First proof, https://example.org/one
2. Second proof, https://example.org/two
3. A survey.

### Official Lean statement (optional)

The [statement](https://example.org/lean) and a proof that must not be copied.
"""

FORM = """# <ID> · <Title>

- **Area:** <one or more areas>

### Description

<The result.>

### Known questions

<Natural questions.>

### References

<The main proofs.>
"""


def test_a_page_in_the_published_form_is_read_in_full():
    assert pr.read(PAGE) == pr.Problem(
        "P07", "A theorem | with a bar", "number theory, geometry", 2, 3,
        "https://example.org/lean")


def test_windows_line_endings_change_nothing():
    assert pr.read(PAGE.replace("\n", "\r\n")) == pr.read(PAGE)


def test_a_section_written_as_prose_is_counted_by_paragraph():
    text = PAGE.replace("- Does it hold in higher dimension? Open.\n"
                        "- Is the constant sharp? Yes.",
                        "First question.\n\nSecond one.\n\nThird.")
    assert pr.read(text).known == 3


def test_a_page_without_a_lean_statement_says_so():
    short = PAGE[:PAGE.index("### Official Lean")]
    assert pr.read(short).lean == ""
    assert "| no |" in pr.table([pr.read(short)])


@pytest.mark.parametrize("text", [
    FORM, "Just some text.", PAGE.replace("### References", "### Sources")])
def test_a_page_that_does_not_follow_the_form_is_refused(text):
    with pytest.raises(ValueError):
        pr.read(text)


@pytest.fixture
def folder(tmp_path):
    (tmp_path / "README.md").write_text("The form:\n" + FORM, encoding="utf-8")
    (tmp_path / "P07.md").write_text(PAGE, encoding="utf-8")
    return tmp_path


def test_the_introduction_is_not_mistaken_for_a_problem(folder):
    good, bad = pr.read_folder(folder)
    assert [p.id for p in good] == ["P07"] and bad == []
    assert pr.main([str(folder)]) == 0


def test_a_page_that_cannot_be_read_is_named_and_not_dropped(folder):
    (folder / "P08").mkdir()
    (folder / "P08" / "README.md").write_text("# P08: no dot", encoding="utf-8")
    good, bad = pr.read_folder(folder)
    assert len(good) == 1 and len(bad) == 1 and bad[0].startswith("P08/README.md")
    assert pr.main([str(folder)]) == 1


def test_an_empty_list_and_a_missing_folder_are_told_apart(tmp_path):
    assert pr.main([str(tmp_path)]) == 1
    assert pr.main([str(tmp_path / "nowhere")]) == 2


def test_every_row_has_as_many_cells_as_the_heading():
    rows = pr.table([pr.read(PAGE)]).splitlines()
    cells = {len(r.replace("\\|", "").split("|")) for r in rows}
    assert len(cells) == 1


def test_a_note_that_exists_is_never_overwritten(folder, tmp_path):
    notes = tmp_path / "private"
    assert pr.main([str(folder), "--notes", str(notes)]) == 0
    note = notes / "P07.md"
    assert note.read_text(encoding="utf-8").startswith("# P07 · A theorem")
    note.write_text("my work", encoding="utf-8")
    assert pr.start_notes([pr.read(PAGE)], notes) == []
    assert note.read_text(encoding="utf-8") == "my work"
