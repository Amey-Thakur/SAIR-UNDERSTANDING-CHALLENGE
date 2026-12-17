<div align="center">

# The code

**One picture in exact arithmetic, and two tools that read an entry.**

[Back to the repository](../README.md) &nbsp;·&nbsp;
[The rehearsal](../rehearsal/README.md) &nbsp;·&nbsp;
[The entry](../entry/README.md) &nbsp;·&nbsp;
[Competition](https://competition.sair.foundation/competitions/understanding-challenge-s1/overview)

</div>

---

The two halves do not depend on each other. The picture does not know that an
entry exists, and the checker does not know what the entry is about.

```mermaid
flowchart LR
    T["picture/turns<br>marked polygons"] --> C["cards<br>drawn from the same numbers"]
    S["picture/slide<br>the rearrangement"] --> C
    T --> S
    E["entry/<br>report, script, log"] --> K["harness/check_entry<br>ready or not"]
    E --> M["harness/time_script<br>seconds per section"]
```

## What each file owns

| File | What it owns |
| :--- | :--- |
| [turns.py](picture/turns.py) | A regular polygon with every side marked, and the identity its area gives. Triangle, square and hexagon are exact, and other polygons and stars use floating point |
| [slide.py](picture/slide.py) | The four triangles, how far each one slides, and a test that the pieces fill the square with no gap and no overlap |
| [check_entry.py](harness/check_entry.py) | Whether an entry breaks a rule, and what it still lacks |
| [time_script.py](harness/time_script.py) | How long the narration takes to say, section by section |

## The rule that shapes everything

Nothing is reported as fine because it could not be measured. A video that is
not there is missing, a file that cannot be read is an error, and a length is
read from the file and never from what somebody wrote down about it.

The geometry keeps the same rule. A corner that does not close raises, and a
polygon with no exact coordinates is refused by the exact code instead of being
rounded into it.
