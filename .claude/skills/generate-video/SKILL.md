---
name: generate-video
description: Use this skill when the user wants you to generate a manim video, such as a narrated 3Blue1Brown-style explainer of a research paper. Covers planning, animation, Kokoro narration, checks and delivery to out/final/video.mp4.
argument-hint: <arXiv or PDF URL> [length, e.g. 4 min] [what to focus on]
---

# Generate a video

Request: $ARGUMENTS

Deliver a short explainer at `out/final/video.mp4` (1080p30, Kokoro voice, captions embedded). It should feel
like someone playing with the idea in front of you, not slides being read aloud. [style.md](style.md) describes
the videos we learn from and why they feel lively. Read it before you storyboard.

Setup is already done and its results are under **Briefing** below, so begin with the paper. Spend your effort on
the story and the pictures. Rendering, voice, timing, captions, caching and layout checks are handled by the
kit; don't rebuild them, and don't research Manim setup. `kit` below means `uv run python -m kit`.

## 1. Read

Read the main body of the paper, and the appendix sections you need. Look at the figures worth recreating.

## 2. Storyboard: `video/storyboard.toml`

Decide first, in one sentence each: the question that hooks the viewer, the single "aha", and the one
visual world that carries the whole video (for example, five bars standing for five possible answers).
Reuse that world throughout, so each new idea is a change to a picture the viewer already knows.
Then pick one small worked example with real numbers in it, and carry it from the first minute to the last.

Then write 5 to 7 chapters in the format shown in the briefing's example:

- **Open on a concrete situation or puzzle** within 5 seconds. No title card first, no "in this video".
- **Chain the chapters.** Each one fixes a problem and exposes the next: "that works, but now...". Let one picture
  of progress (a chart, a meter, a score) come back after each fix.
- **Fail first, then fix.** Run the example the obvious way and let it go visibly wrong. Later, run the same
  animation again with the paper's idea and let it come out right.
- **One idea per beat**, at most 32 words, usually 15 to 25. Write speech that flows: sentences of about 16 words,
  joined with "so", "but", "because" and "which", with contractions. A run of five-word sentences sounds like a
  slideshow. Keep a short one for the punch: "But a score isn't a weight."
- **Say what the viewer is thinking.** Voice the objection ("so is that it?"), then answer it.
- **Show before you name.** Picture first, then the word, then the symbol.
- **`show` describes motion and names its words**, such as "on 'collapses', probability drains out of four bars
  into one". Plan two to four motions per beat. If it could be a slide, redesign it.
- **Interactive feel:** at least 30% of beats are `live`, meaning a quantity changes and the picture
  responds. Most chapters have an `ask` beat: the viewer predicts, then sees the answer.
- **Few symbols:** at most 35% equation or text beats, never more than two in a row. Skip algebra that
  doesn't carry the aha; animate the step that does.
- **Results as pictures:** charts that grow or race, not bullet lists. The paper's own table or figure also works, with
  the row that matters highlighted and its source in the corner.
- **Let it be fun.** Once or twice, after something dense, rest on a light visual joke made from the video's own
  objects. Draw it yourself: no memes, footage or characters that belong to someone else.
- **Be exact about claims.** Every number needs a `source` you have checked in the paper. Label toy
  or schematic data as such on screen. Include the paper's main limitation.
- End by returning to the opening situation, now understood.

Reread the plan once as a viewer: cut what doesn't serve the aha, and replace the three weakest `show` lines.
Then run `kit lint` and fix what it reports. When it passes, it starts making the narration in the background.
If a draft reports that a word sounds wrong, fix it with `[pronounce]` or `{shown|spoken}` in `say`.

## 3. Animate: one file per chapter

Write the riskiest chapter first (usually the aha), run `kit draft 03_trick`, and look at it. Once its look is
right, write all the other chapters in one go. Put shared helpers in `video/shared.py` and import them with
`from video.shared import *`. The kit's building blocks are listed in the briefing; beyond them, use anything
in Manim. Custom visuals are encouraged.

- **Land motion on words.** `self.until("red wins")` holds until the voice is about to say it, then you play a
  motion of about 0.5 s. Start something new about every 2 seconds; the draft reports the average and rejects 3.
- Short motions on cue beat one slow drift stretched over the sentence. Save long moves, sized from the beat's
  `t`, for `live` sweeps the viewer should watch.
- **Change objects, don't replace them.** Move, refill, recolour or relabel what is there, and let quantities travel:
  a value flies out of its source and into the sum. Clear the screen only when the subject changes.
- Dim what isn't being discussed. Keep the camera still unless there is something small to look at.
- Drive `live` beats with a `ValueTracker`, computing real values (a real softmax, real gradient steps).
- Give each colour one meaning for the whole video.
- Fill the frame: the main picture should span most of it. Text size is 32 or more; 26 is the hard minimum.
- To replace something in the same spot use `self.swap`, not `FadeOut` and `FadeIn` in one `play`.
- To push something into the background use `dim(...)`; `set_opacity` turns outlined shapes solid.
- To draw the eye to part of an equation, change its colour or use `Indicate(..., scale_factor=1.2)` at most.
- Typst math is not LaTeX: `frac(a, b)`, `pi_"ref"`, `EE`, `cal(L)`, `hat(r)`. Label parts with
  `{{ x : name }}`, then use `paint(eq, name=RED)` or `eq.select("name")`. When a term will cancel, put its
  sign inside the label: `{{ + beta log Z : z }}`.
- `DecimalNumber` and `Axes(include_numbers=True)` need LaTeX unless given `mob_class=Text` or
  `label_constructor=Text`. `BarChart` always needs it, so use `Bars`.

## 4. Draft, look, fix

`kit draft` renders only changed chapters, lists every problem at once, and makes review sheets: the middle and
end of each beat, plus the whole video at one frame every 3 seconds. Open them and ask of each beat:

- Does the picture alone explain the sentence?
- Does something change on each key word, or does the voice run on over a held picture?
- Is the frame well used, and is the eye led to one thing?
- Does anything collide or crowd?
- Does what is shown match what is said, and match the paper?

Fix everything you found in one pass, then draft again and look at the changed sheets, because fixes cause
new problems. Plan on two rounds. Do a third only for a real error, not for polish.

## 5. Deliver

Run `kit final`. It refuses while problems remain; use `--accept` only when each one is deliberate, and say so.

Report: the path and length, what you checked, what you could not (you can't hear the voice or watch it in
real time), any illustrative data, and the output of `kit timings`.

# Briefing

```!
uv run python -m kit start <<'KIT_REQUEST'
$ARGUMENTS
KIT_REQUEST
```
