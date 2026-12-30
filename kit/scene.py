"""Narrated: a Manim scene paced by the storyboard, which reports its own layout problems."""

import inspect
import json
from contextlib import contextmanager
from pathlib import Path

from manim import *

from . import project, voice

LONGEST_STILL = 3.0  # seconds
SMALLEST_TEXT = 26  # font size after scaling
SAFE_X, SAFE_Y = config.frame_width / 2 - 0.1, config.frame_height / 2 - 0.1


def _name(text):
    if isinstance(text, DecimalNumber):
        return f"the number {text.get_value():.4g}"
    return repr(getattr(text, "kit_text", None) or getattr(text, "text", type(text).__name__))


def _texts(mob):
    """Every piece of text on show, including counters and plain Manim Text, outermost only."""
    if getattr(mob, "kit_text", None) or isinstance(mob, (DecimalNumber, Text)):
        return [mob] if _visible(mob) else []
    return [t for m in mob.submobjects for t in _texts(m)]


def _solids(mob):
    """Filled boxes such as bars, which should not run through text."""
    return [m for m in mob.get_family() if isinstance(m, Rectangle) and m.get_fill_opacity() > 0.5
            and m.width * m.height > 0.02]


def _inside(text, box):
    """Text placed on a card or bar on purpose sits within it."""
    return (box.get_left()[0] <= text.get_left()[0] and text.get_right()[0] <= box.get_right()[0]
            and box.get_bottom()[1] <= text.get_bottom()[1] and text.get_top()[1] <= box.get_top()[1])


def _visible(mob):
    return any(max(m.get_fill_opacity(), m.get_stroke_opacity() if m.get_stroke_width() else 0) > 0.12
               for m in mob.family_members_with_points() if isinstance(m, VMobject))


def _overlap(a, b):
    """Shared area as a fraction of the smaller box."""
    w = min(a.get_right()[0], b.get_right()[0]) - max(a.get_left()[0], b.get_left()[0])
    h = min(a.get_top()[1], b.get_top()[1]) - max(a.get_bottom()[1], b.get_bottom()[1])
    if w <= 0 or h <= 0:
        return 0.0
    return w * h / max(min(a.width * a.height, b.width * b.height), 1e-6)


def _starts(animation, at=0.0, scale=1.0):
    """When each movement inside an animation begins, looking into staggered groups."""
    if not isinstance(animation, AnimationGroup) or not animation.animations:
        return [at]
    scale *= animation.run_time / max(animation.max_end_time, 1e-6)
    return [s for a, start, _ in animation.anims_with_timings for s in _starts(a, at + start * scale, scale)]


def _flat(animations):
    for a in animations:
        if isinstance(a, AnimationGroup):
            yield from _flat(a.animations)
        elif isinstance(a, Animation):
            yield a


class Narrated(MovingCameraScene):
    def setup(self):
        super().setup()
        self.chapter = Path(inspect.getfile(type(self))).stem
        beats = project.load().chapters.get(self.chapter)
        if beats is None:
            raise SystemExit(f"{self.chapter}.py has no matching chapter in storyboard.toml")
        self._todo, self._marks, self._problems, self._now = list(beats), [], {}, "start"
        self._still = self._still_run = 0.0
        self._beat, self._began, self._cue, self._moves = None, 0.0, 0.0, []

    @contextmanager
    def beat(self, id, pad=0.2):
        """Play one storyboard beat; yields the narration length in seconds.

        Place short motions on the words they belong to with `self.until("word")`. Size long
        `live` sweeps from t, `run_time=0.6 * t`. `ask` beats get a pause to think.
        """
        if not self._todo or self._todo[0].id != id:
            expected = self._todo[0].id if self._todo else "no more beats"
            raise ValueError(f"beat {id!r} is out of order; the storyboard expects {expected!r}")
        beat, self._now = self._todo.pop(0), id
        length, start = voice.seconds(beat), self.time
        pad += 0.7 if beat.ask else 0
        self._beat, self._began, self._cue = beat, start, 0.0
        yield length
        left = length + pad - (self.time - start)
        if left < -1:
            self._problem(f"animation runs {-left:.1f}s past the narration")
        if left > 1 / config.frame_rate:
            self.wait(left)
        self._marks.append({"id": id, "start": start, "end": self.time})
        self._now = f"after {id}"

    def until(self, phrase, lead=0.1):
        """Hold until just before the voice says `phrase`, so the next motion lands on it.

        with self.beat("scores"):              # "Each paper gets a score, and red wins."
            self.until("score"); self.play(*bars.to(scores), run_time=0.5)
            self.until("red wins"); self.play(Indicate(red), run_time=0.5)
        Cues go in the order they are spoken. Until then the picture holds, or keeps following its updaters.
        """
        self._cue = voice.when(self._beat, phrase, self._cue)
        left = self._began + self._cue - lead - self.time
        if left > 1 / config.frame_rate:
            self.wait(left)
        elif left < -0.4:
            self._problem(f"{phrase!r} is said {-left:.1f}s before its motion starts; shorten what comes before it")

    def play(self, *args, **kwargs):
        anims = list(_flat(args))
        leaving = [t for a in anims if isinstance(a, FadeOut) for t in _texts(a.mobject)]
        arriving = [t for a in anims if a.is_introducer() for t in _texts(a.mobject)]
        for old in leaving:
            for new in arriving:
                if _overlap(old, new) > 0.1:
                    self._problem(f"crossfade overlap: {_name(old)} fades out under {_name(new)}; "
                                  "use self.swap()")
        start = self.time
        for a in anims:
            if isinstance(a, Indicate) and a.scale_factor > 1.25:
                self._problem(f"Indicate(scale_factor={a.scale_factor}) swells over its neighbours; use 1.2 or less")
        super().play(*args, **kwargs)
        # play(run_time=...) stretches its animations, so read the timings after it has run.
        self._moves += [start + s for a in self.animations or [] if not isinstance(a, Wait) for s in _starts(a)]
        # self.wait() also arrives here, as a Wait animation. It counts as still
        # unless something on screen is moving by itself.
        if anims and all(isinstance(a, Wait) for a in anims) and not self.should_update_mobjects():
            before, spent = self._still_run, self.time - start
            self._still += spent
            self._still_run += spent
            if before <= LONGEST_STILL < self._still_run:
                self._problem(f"frozen for more than {LONGEST_STILL:.0f}s; keep something moving")
        else:
            self._still_run = 0.0
        self._check_layout()

    def swap(self, old, new, **kwargs):
        """Replace text in the same place without the two overlapping mid-fade."""
        self.play(FadeOut(old), run_time=0.35)
        self.play(FadeIn(new, **kwargs), run_time=0.55)

    def focus(self, *mobs, zoom_out=1.6, run_time=1.0):
        """Push the camera in on something. unfocus() returns to the full frame."""
        group = VGroup(*mobs)
        width = max(group.width, group.height * config.aspect_ratio) * zoom_out
        self.play(self.camera.frame.animate.set(width=min(width, config.frame_width)).move_to(group),
                  run_time=run_time)

    def unfocus(self, run_time=0.8):
        self.play(self.camera.frame.animate.set(width=config.frame_width).move_to(ORIGIN), run_time=run_time)

    def clear_all(self, run_time=0.6):
        for m in self.mobjects:
            m.clear_updaters()
        if self.mobjects:
            self.play(*[FadeOut(m) for m in self.mobjects], run_time=run_time)

    def _problem(self, text):
        self._problems.setdefault(text, self._now)

    def _check_layout(self):
        texts = list({id(t): t for m in self.mobjects for t in _texts(m)}.values())
        for t in (t for t in texts if hasattr(t, "kit_size")):
            size = t.kit_size * t.height / max(t.kit_height, 1e-6)
            if size < SMALLEST_TEXT - 0.5:
                self._problem(f"too small to read (size {size:.0f}, minimum {SMALLEST_TEXT}): {t.kit_text!r}")
        if self.camera.frame.width > config.frame_width - 0.01:  # not zoomed in
            for m in self.mobjects:
                if m is self.camera.frame or not m.family_members_with_points() or not _visible(m):
                    continue
                if (m.get_right()[0] > SAFE_X or m.get_left()[0] < -SAFE_X
                        or m.get_top()[1] > SAFE_Y or m.get_bottom()[1] < -SAFE_Y):
                    inside = _texts(m)
                    name = _name(inside[0]) if inside else type(m).__name__
                    self._problem(f"off screen: {name}")
        for i, a in enumerate(texts):
            for b in texts[i + 1:]:
                if _overlap(a, b) > 0.1:
                    self._problem(f"text overlap: {_name(a)} and {_name(b)}")
        for box in {id(s): s for m in self.mobjects for s in _solids(m)}.values():
            for t in texts:
                if _overlap(t, box) > 0.1 and not _inside(t, box):
                    self._problem(f"a filled box runs through {_name(t)}")

    def tear_down(self):
        if self._todo:
            raise ValueError(f"beats never played: {[b.id for b in self._todo]}")
        out = Path(config.media_dir) / "marks.json"
        out.write_text(json.dumps({"beats": self._marks, "moves": sorted(self._moves), "length": self.time, "still": self._still,
                                   "problems": [f"{where}: {text}" for text, where in self._problems.items()]}))
