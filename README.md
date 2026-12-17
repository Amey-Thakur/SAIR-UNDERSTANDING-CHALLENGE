<div align="center">

<a href="https://competition.sair.foundation/competitions/understanding-challenge-s1/overview" title="SAIR Foundation, open the competition"><img src=".github/assets/sair-mark.png" alt="SAIR Foundation mark, links to the competition" width="76"></a>

# Understanding Challenge

**Once you see why a result is true, what does that let you discover?**

<br>

A computer can check a proof and an AI can find one. Seeing why the result is
true, and knowing what to ask next, is still hard. This challenge takes a known
theorem whose proof is difficult to follow and asks for both. This repository
holds the method, a worked rehearsal that shows it on one picture, and a
checker that says whether an entry could be submitted.

<br>

[Documentation](docs/README.md) &nbsp;·&nbsp;
[The rehearsal](rehearsal/README.md) &nbsp;·&nbsp;
[The entry](entry/README.md) &nbsp;·&nbsp;
[Competition](https://competition.sair.foundation/competitions/understanding-challenge-s1/overview) &nbsp;·&nbsp;
[Discussions](https://github.com/Amey-Thakur/SAIR-UNDERSTANDING-CHALLENGE/discussions)

<br>

[![License](https://img.shields.io/badge/License-CC_BY_4.0-lightgrey)](LICENSE)
[![SAIR](https://img.shields.io/badge/SAIR-Understanding-340825)](https://competition.sair.foundation/competitions/understanding-challenge-s1/overview)
[![Status](https://img.shields.io/badge/Status-Registered-D29922)](https://competition.sair.foundation/competitions/understanding-challenge-s1/overview)
[![Technology](https://img.shields.io/badge/Technology-Python_|_Lean_4_|_LaTeX-8250DF)](#run-it)
[![Season](https://img.shields.io/badge/Season-1-3949AB)](https://competition.sair.foundation/competitions/understanding-challenge-s1/overview)
[![Author](https://img.shields.io/badge/Author-Amey_Thakur-0969DA)](https://github.com/Amey-Thakur)

<br>

<a href="https://github.com/Amey-Thakur" title="Amey Thakur on GitHub"><img src=".github/assets/understanding-sair.gif" alt="Four right triangles sit inside a square. Three of them slide, so that the squares on a and b become the square on c. Two arrows then lead to the same construction in a triangle and in a hexagon, with the identity each one gives." width="100%"></a>

</div>

---

<br>

## The challenge

Pick a known result whose proof is hard to understand, and do two things with
it.

<table>
<tr>
<td width="50%" valign="top">

### 💡 Understand

**Why is it true?** Find the key idea that makes the result work, and say why
the hardest step of the proof holds.

A new proof is welcome if it shows the reason better than the old one.

</td>
<td width="50%" valign="top">

### 🔭 Discover

**What comes next?** Find a question that grows out of that idea, and take it
as far as possible: an answer, a special case, or evidence.

The question, or what is found, has to be new.

</td>
</tr>
</table>

Each team explains both in a video for a mathematician from another field, with
a written report that lets a judge check every claim. Co-organised by
**Susquehanna and the SAIR Foundation**, with Hugging Face as supporting
partner, and inspired by the Caltech x SAIR Mathathon.

| Part | Rule |
| :--- | :--- |
| **Team** | One to four people |
| **Video** | At most 15 minutes, in the team's own voices |
| **Report** | At most 10 pages, in LaTeX |
| **Lean 4** | Optional. [Lean](https://lean-lang.org/) is a language in which a computer checks every step of a proof, so it is evidence for the claims it verifies |
| **Tools** | Any, including AI, with a statement of how they were used |
| **Scoring** | By judges, and by a panel of AI models with the same rubric |

<br>

## Why it is hard

| Difficulty | Why it bites |
| :--- | :--- |
| **A checked proof is not an explained one** | Every line can be correct while the reason stays hidden, and the reason is what is being judged |
| **The hardest step is easy to miss** | It is often the one a text passes over with "clearly", so it has to be found before it can be explained |
| **The question has to be new** | Everything listed on the official problem page already counts as known |
| **The audience works in another field** | Fifteen minutes leaves no room for background the idea does not need |

<br>

<div align="center">

<img src=".github/assets/understanding.gif" alt="The challenge in brief: from a known result to its key idea to a new question, one construction read in three polygons, and the limits on the video, the report and the team." width="100%">

<sub>The same challenge in brief, with the limits an entry has to meet.</sub>

</div>

<br>

## The picture at the top

The competition page opens with one of the best-known picture proofs. Four
copies of a right triangle sit in a square of side `a + b` and leave the squares
on `a` and on `b`. Three of them slide, none of them turns, and what they leave
is the square on `c`.

It looks finished, and it leaves one step unsaid. **Why is the tilted shape in
the middle a square?** Because a quarter turn carries the whole figure onto
itself, so every side and every corner of the middle shape is the same as the
next one.

Nothing in that reason needs four sides. In a regular polygon with `n` sides, an
`n`-th of a turn does the same work:

| Outer figure | What fills it | What follows | `c²` when `a = 2`, `b = 3` |
| :--- | :--- | :--- | :---: |
| **Triangle** | `(a + b)² = c² + 3ab` | `c² = a² + b² − ab` | 7 |
| **Square** | `(a + b)² = c² + 2ab` | `c² = a² + b²` | 13 |
| **Hexagon** | `6(a + b)² = 6c² + 6ab` | `c² = a² + b² + ab` | 19 |

The triangle and the hexagon are counted in small equilateral triangles of side
one, and the square in unit squares.

> [!IMPORTANT]
> None of this is new, so none of it could be entered. The three lines are the
> law of cosines at 60, 90 and 120 degrees. It is a rehearsal: a small case
> where the method can be seen working, including the step where a question
> fails the novelty rule. [The rehearsal](rehearsal/README.md) follows it to
> the end, with a [report](rehearsal/report/main.tex) and a
> [script](rehearsal/script.md) in the form an entry takes.

<br>

## Where the entry stands

Team **AMEY**, `UCS01-T00001`, one member. Read on 16 December 2026.

| Stage | State |
| :--- | :--- |
| Registration | Done |
| Problem | Waiting for the official list, due 10 January 2027 |
| Key idea, question, findings | Not started, because there is no problem yet |
| Video and report | Templates, a checker and one rehearsed example of each text are ready |

The checker reports the same state from the files themselves:

```bash
python -m src.harness.check_entry entry --draft
```

<br>

## What this repository does

The organisers publish the rules and the problem list in the
[official challenge repository](https://github.com/SAIRcompetition/understanding-challenge-season1).
This repository holds the independent parts.

| Path | What it holds |
| :--- | :--- |
| **[docs/](docs/README.md)** | The rules read closely, the working calendar, how a problem is chosen, how novelty is checked and how the video is recorded |
| **[rehearsal/](rehearsal/README.md)** | The method on one small theorem, with a report, a narration script, the geometry checked in Python and the algebra in Lean |
| **[entry/](entry/README.md)** | The entry itself: report, narration script, novelty log and statement of tools |
| **[src/picture/](src/picture/)** | The geometry of the rehearsal, in exact arithmetic |
| **[src/harness/](src/harness/)** | The entry checker, the narration timer and the reader for the official problem list |
| [tests/](tests/) | What is actually verified, run with `python -m pytest` |

<br>

## Run it

Python 3.10 or newer. The geometry needs nothing else, and `pypdf` is used only
to count the pages of a finished report.

```bash
python -m pip install pytest pypdf
python -m pytest tests -q
```

Check the picture, with every length exact:

```bash
python -m src.picture.turns
```

Check the algebra, with the Lean version that
[elan](https://github.com/leanprover/elan) reads from the folder:

```bash
cd rehearsal/lean
lean Rearrangement.lean
```

Time the narration before recording it:

```bash
python -m src.harness.time_script rehearsal/script.md
```

Turn the official problem list into a shortlist, once it is published:

```bash
git clone https://github.com/SAIRcompetition/understanding-challenge-season1
python -m src.harness.problems understanding-challenge-season1/problems
```

The cards are generated. The first follows the competition's own artwork and is
drawn from the same coordinates the tests check. They need Pillow and NumPy, and
they use fonts that ship with Windows:

```bash
python -m pip install pillow numpy
python .github/scripts/build_sair_card.py .github/assets
python .github/scripts/build_briefing_card.py .github/assets
python .github/scripts/build_social_preview.py .github/social-preview.png
```

<br>

## Key dates

| | |
| :--- | :--- |
| Registration and problem proposals opened | 10 December 2026 |
| Registration and proposals close, problem list published | 10 January 2027 |
| Teams and problems final, submission opens | 20 January 2027 |
| **Submission deadline** | **5 March 2027** |
| Judging | 5 to 26 March 2027 |
| Results, with reviews for every team | 31 March 2027 |

How these weeks are divided up here is in the
[working calendar](docs/competition/calendar.md).

<br>

## Reading further

- [The Understanding Challenge](https://competition.sair.foundation/competitions/understanding-challenge-s1/overview), the competition and its rules
- [The official challenge repository](https://github.com/SAIRcompetition/understanding-challenge-season1), where the problem list is published
- [The Caltech x SAIR Mathathon](https://mathathonchallenge.com/), the event that inspired this one
- W. P. Thurston, [*On proof and progress in mathematics*](https://arxiv.org/abs/math/9404236), Bull. Amer. Math. Soc. **30** (1994), on what understanding adds to a proof
- [SAIR Foundation](https://sair.foundation/) and [Susquehanna](https://sig.com/), which organise the challenge

<br>

---

<div align="center">

**[SAIR Foundation competitions index](https://github.com/Amey-Thakur/SAIR-FOUNDATION-FOR-SCIENCE-AND-AI-RESEARCH)**

Every SAIR challenge, what each one asks, the dates that govern it, and where
the work lives.

<br>

Prepared by **[Amey Thakur](https://github.com/Amey-Thakur)** &nbsp;·&nbsp;
ORCID [0000-0001-5644-1575](https://orcid.org/0000-0001-5644-1575) &nbsp;·&nbsp;
SAIR [ID 25789315](https://sair.foundation/u/25789315)

<sub>Released under <a href="LICENSE">CC BY 4.0</a>, with citation metadata in <a href="CITATION.cff">CITATION.cff</a>.</sub>

</div>
