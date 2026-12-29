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


def _texts(mob):
    return [m for m in mob.get_family() if getattr(m, "kit_text", None) and _visible(m)]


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

    @contextmanager
    def beat(self, id, pad=0.2):
        """Play one storyboard beat; yields the narration length in seconds.

        Size animations from it, `run_time=0.6 * t`, so the picture moves while the voice
        speaks. Whatever is left over is a frozen frame. `ask` beats get a pause to think.
        """
        if not self._todo or self._todo[0].id != id:
            expected = self._todo[0].id if self._todo else "no more beats"
            raise ValueError(f"beat {id!r} is out of order; the storyboard expects {expected!r}")
        beat, self._now = self._todo.pop(0), id
        length, start = voice.seconds(beat), self.time
        pad += 1.2 if beat.ask else 0
        yield length
        left = length + pad - (self.time - start)
        if left < -1:
            self._problem(f"animation runs {-left:.1f}s past the narration")
        if left > 1 / config.frame_rate:
            self.wait(left)
        self._marks.append({"id": id, "start": start, "end": self.time})
        self._now = f"after {id}"

    def play(self, *args, **kwargs):
        anims = list(_flat(args))
        leaving = [t for a in anims if isinstance(a, FadeOut) for t in _texts(a.mobject)]
        arriving = [t for a in anims if a.is_introducer() for t in _texts(a.mobject)]
        for old in leaving:
            for new in arriving:
                if _overlap(old, new) > 0.1:
                    self._problem(f"crossfade overlap: {old.kit_text!r} fades out under {new.kit_text!r}; "
                                  "use self.swap()")
        start = self.time
        super().play(*args, **kwargs)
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
        for t in texts:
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
                    name = repr(inside[0].kit_text) if inside else type(m).__name__
                    self._problem(f"off screen: {name}")
        for i, a in enumerate(texts):
            for b in texts[i + 1:]:
                if _overlap(a, b) > 0.1:
                    self._problem(f"text overlap: {a.kit_text!r} and {b.kit_text!r}")

    def tear_down(self):
        if self._todo:
            raise ValueError(f"beats never played: {[b.id for b in self._todo]}")
        out = Path(config.media_dir) / "marks.json"
        out.write_text(json.dumps({"beats": self._marks, "length": self.time, "still": self._still,
                                   "problems": [f"{where}: {text}" for text, where in self._problems.items()]}))
