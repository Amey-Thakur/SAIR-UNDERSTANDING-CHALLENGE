<div align="center">

# The entry

**Everything that will be submitted, and a checker that says when it can be.**

[Back to the repository](../README.md) &nbsp;·&nbsp;
[Working calendar](../docs/competition/calendar.md) &nbsp;·&nbsp;
[The rules, read closely](../docs/competition/analysis.md) &nbsp;·&nbsp;
[Competition](https://competition.sair.foundation/competitions/understanding-challenge-s1/overview)

</div>

---

> [!NOTE]
> The problem list is published on 10 January 2027. Until then these are
> templates, and nothing here is a claim about mathematics.

| File | What it holds |
| :--- | :--- |
| [entry.json](entry.json) | The team, the problem, the question, and where the video and report are |
| [report/main.tex](report/main.tex) | The report, at most ten pages |
| [script.md](script.md) | The narration, with a time allowed for each section |
| [novelty.md](novelty.md) | Every search made for prior work, with its date |
| [tools-used.md](tools-used.md) | How AI and other tools were used |

The [rehearsal](../rehearsal/README.md) has a finished
[report](../rehearsal/report/main.tex) and [script](../rehearsal/script.md) in
the same order, as an example of how each section reads when it is filled in.

## Check it

```bash
python -m src.harness.check_entry entry --draft
python -m src.harness.time_script entry/script.md
```

With `--draft` the checker fails only on a rule that is broken. Without it, an
entry that is merely unfinished fails too, and an exit code of 0 means it is
ready to submit. Each line of output is marked `published` for a rule the
organisers state, or `house` for one added here.

## Build the report

```bash
cd entry/report
tectonic main.tex
```

Any LaTeX distribution works. [Tectonic](https://tectonic-typesetting.github.io/)
is the one the continuous integration uses.

## What is not kept here

The recorded video is too large for the repository and is linked from
`entry.json` once it is public. Working notes stay in a private folder that git
ignores until the submission deadline.
