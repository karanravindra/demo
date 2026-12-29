---
name: generate-video
description: Use this skill when the user wants you to generate a manim video, such as a narrated 3Blue1Brown-style explainer of a research paper. Covers planning, animation, Kokoro narration, checks and delivery to out/final/video.mp4.
---

# Generate a video

Deliver a 3 to 5 minute explainer at `out/final/video.mp4` (1080p30, Kokoro voice, captions embedded).
It should feel like someone playing with the idea in front of you, not slides being read aloud.

Spend your effort on the storyboard and the visuals. The kit already handles rendering, voice, timing,
captions, caching and most layout checks, so don't rebuild those or research Manim setup.
`kit` below means `uv run python -m kit`.

## 1. Set up and read

Run these two together:

```sh
uv run python -m kit setup
uv run python -m kit paper https://arxiv.org/abs/XXXX.XXXXX
```

Read `build/video/paper/paper.txt`: the main body fully, the appendix where you need it. Look at the
page images for figures worth recreating. Then read `examples/demo/` and `kit/look.py`.

## 2. Storyboard: `video/storyboard.toml`

Decide first, in one sentence each: the question that hooks the viewer, the single "aha", and the one
visual world that carries the whole video (for example, five bars standing for five possible answers).
Reuse that world throughout, so each new idea is a change to a picture the viewer already knows.

Then write 5 to 7 chapters, 30 to 45 beats in total:

- **Open on a concrete situation or puzzle** within 5 seconds. No title card first, no "in this video".
- **One idea per beat**, at most 26 words, usually 10 to 20. Conversational, with contractions.
- **Show before you name.** Picture first, then the word, then the symbol.
- **`show` describes motion**, such as "the knob slides left and probability drains out of four bars into one".
  If it could be a slide, redesign it.
- **Interactive feel:** at least 30% of beats are `live`, meaning a quantity changes and the picture
  responds. Use at least one `ask` beat in most chapters: the viewer predicts, then sees the answer.
- **Few symbols:** at most 35% equation or text beats, never more than two in a row. Skip algebra that
  doesn't carry the aha; animate the step that does.
- **Results as pictures:** charts that grow or race, not bullet lists.
- **Be exact about claims.** Every number needs a `source` you have checked in the paper text. Label toy
  or schematic data as such on screen. Include the paper's main limitation.
- End by returning to the opening situation, now understood.

Run `kit lint` and fix what it reports. Then reread the plan once as a viewer: cut anything that doesn't
serve the aha, and replace the three weakest `show` lines.

## 3. Start the voice in the background

Run `kit voice` as a background command and carry on. It makes the narration, then transcribes it back
to catch mispronunciations. Fix real ones with `[pronounce]` or `{shown|spoken}` in `say`. Editing the
text of one beat only remakes that clip.

## 4. Animate: one file per chapter

```python
from kit.stage import *            # Manim, numpy, the house style and Narrated

class Chapter(Narrated):           # always this name
    def construct(self):
        with self.beat("knob") as t:                 # t = narration seconds
            self.play(FadeIn(slider), run_time=0.5)
            self.play(beta.animate.set_value(0.4), run_time=0.7 * t)
        self.clear_all()
```

Write the riskiest chapter first (usually the aha), run `kit draft 03_trick`, and look at it. Once its look
is right, write all the other chapters in one go. Put helpers that chapters share in `video/shared.py` and
import them with `from video.shared import *`.

Building blocks in `kit/look.py`: `T` text, `M` math, `paint`, `heading`, `card`, `code`, `dim`, `Bars`,
`Slider`, `Curve`, `flow`. On the scene: `self.swap(old, new)`, `self.focus(mob)`, `self.unfocus()`,
`self.clear_all()`. Beyond these, use anything in Manim; custom visuals are encouraged.

Rules that prevent the usual problems:

- Size `run_time` from `t`, so motion fills the narration. Leftover time is a frozen frame.
- Drive `live` beats with a `ValueTracker`, computing real values (a real softmax, real gradient steps).
- Give each colour one meaning for the whole video.
- Fill the frame. Text size is 32 or more; 26 is the hard minimum.
- To replace something in the same spot use `self.swap`, not `FadeOut` and `FadeIn` in one `play`.
- To push something into the background use `dim(...)`; `set_opacity` turns outlined shapes solid.
- Typst math is not LaTeX: `frac(a, b)`, `pi_"ref"`, `EE`, `cal(L)`, `hat(r)`. Label parts with
  `{{ x : name }}`, then use `paint(eq, name=RED)` or `eq.select("name")`. When a term will cancel, put its
  sign inside the label: `{{ + beta log Z : z }}`.
- `DecimalNumber` and `Axes(include_numbers=True)` need LaTeX unless given `mob_class=Text` or
  `label_constructor=Text`. `BarChart` always needs it, so use `Bars`. `Slider` already handles this.
- Bars that go below zero need `Bars(..., low=<lowest value>)`.

## 5. Draft, look, fix

`kit draft` renders only changed chapters, lists problems, and makes one review sheet per changed chapter in
`build/video/review/` showing the middle and end of every beat. All render errors are listed together,
so fix them all before running it again.

Open every new sheet and ask of each beat:
- Does the picture alone explain the sentence?
- Is the frame well used, and is the eye led to one thing?
- Does anything collide, including shapes, which the text-overlap check can't see?
- Does what is shown match what is said, and match the paper?

Fix everything you found in one pass, then draft again and look at the changed sheets, because fixes cause
new problems. Plan on two rounds. Do a third only for a real error, not for polish.

## 6. Deliver

Run `kit final`. It refuses while problems remain; use `--accept` only when each one is deliberate, and say so.
It writes `out/final/video.mp4` and `video.srt`, and checks the file.

Report: the path and length, what you checked, what you could not (you can't hear the voice or watch it in
real time), any illustrative data, and the output of `kit timings`.
