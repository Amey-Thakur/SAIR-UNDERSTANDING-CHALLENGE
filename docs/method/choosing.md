<div align="center">

# Choosing a problem

**Ten days, one choice, and no way to change it afterwards.**

[Documentation](../README.md) &nbsp;·&nbsp;
[Checking novelty](novelty.md) &nbsp;·&nbsp;
[Working calendar](../competition/calendar.md)

</div>

---

Problem selection opens on 10 January 2027 and closes on 20 January, and after
that the choice is final. The organisers' rubric is not published, so the
questions below are this repository's own and are not a guess at theirs.

## Six questions

Each is scored 0, 1 or 2 after a day with the problem.

| Question | What earns a 2 |
| :--- | :--- |
| Can the key idea be said in two sentences? | It can, without a symbol |
| Can the hardest step be isolated? | It can be named, and so can what fails without it |
| Does the idea work anywhere else? | One other setting has been tried and something happened |
| Is there room for a new question? | The first search found nothing, and the known questions leave a gap |
| Can evidence be gathered quickly? | A first computation ran the same day |
| Can it be explained to someone in another field? | Three minutes are enough for the background |

## Three reasons to stop

Any one of these removes a problem, whatever it scored.

1. The best question found is already on the official problem page.
2. The proof cannot be written out without looking at the source.
3. The evidence would need a computation that a judge could not repeat.

## The shortlist

Filled in once the list is published. One command reads every problem page,
prints the table with the facts in place and the scores empty, and starts a
private note for each problem:

```bash
git clone https://github.com/SAIRcompetition/understanding-challenge-season1
python -m src.harness.problems understanding-challenge-season1/problems --notes private
```

A page that does not follow the published form is named, so that no problem is
left out unnoticed. The notes go into a folder that git ignores, and a note that
already exists is never overwritten.

## The rehearsal, scored the same way

The [rehearsal](../../rehearsal/README.md) on the Pythagorean picture scores
well on five of the six and nothing on *room*, because the question it opens was
answered long ago. A high total is not enough if the fourth question is a zero,
which is why that question is searched for in the first week and not the last.
