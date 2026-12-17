<div align="center">

# Recording the video

**Fifteen minutes at most, in the team's own voices.**

[Documentation](../README.md) &nbsp;·&nbsp;
[The script for the entry](../../entry/script.md) &nbsp;·&nbsp;
[The script for the rehearsal](../../rehearsal/script.md)

</div>

---

Two things on this page are rules of the organisers: the video lasts at most 15
minutes, and the team narrates it in its own voices. That rules out synthetic
speech, including a synthetic copy of one's own voice. Everything else is this
repository's advice.

## Before recording

1. **Run the script through the timer.** It estimates 140 words a minute.
   ```bash
   python -m src.harness.time_script entry/script.md
   ```
2. **Read it aloud once with a clock.** Divide the words by the minutes and pass
   the result back with `--wpm`. From then on the estimate is about this voice
   and not an average one.
3. **Say it to somebody in another field.** Where they stop following is where
   the script is wrong.

The [rehearsal script](../../rehearsal/script.md) takes about five minutes to
read, and it is there to be used for the second step before the real one exists.

## While recording

- Record the voice one section at a time, in one sitting, so that the sound
  matches from section to section.
- Leave two seconds of silence at both ends of each section. They are where the
  cuts go.
- Show the picture before the symbols, and leave it on screen while it is being
  explained.
- Read every formula aloud. A viewer who looked away should still be able to
  follow.

## Exporting

An MP4 in H.264 with AAC sound, at 1920 by 1080, plays almost everywhere.
Captions help a viewer who cannot use sound, and a judge who wants to find a
sentence again.

Some recorders write a fragmented MP4, which does not state its full length at
the start. The checker refuses to measure one and prints the command that
rewrites it without losing quality.

## Afterwards

Set `video.file` in [entry.json](../../entry/entry.json), set
`narrated_by_the_team` to `true` only if it is, and let the file be measured:

```bash
python -m src.harness.check_entry entry
```
