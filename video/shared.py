"""BLUE = ordinary model, ORANGE = what a record adds, GREEN = the right answer, RED = impossible or wrong,
YELLOW = time, PURPLE = the lookup table."""
from kit.stage import *

# seconds: README record table and the maintainer's merge timings
TIMES = {88: 74.6, 89: 73.8, 90: 68.0, 91: 67.6, 92: 39.9}
IDEA = {88: "partial credit · \\@jvarho", 89: "8-bit, borrowed scale · \\@Mister-dev-oss + 4",
        90: "narrow glances, more 8-bit · \\@theonlyglitch\\_", 91: "no impossible words · \\@jvarho",
        92: "a rebuild · \\@DevenPzak"}
LANE_X, LANE_U = -3.35, 0.113


class Lanes(VGroup):
    """One lane per record, filled to its training time. `done` lanes start full."""

    def __init__(self, done=(), y=2.35, gap=1.15):
        super().__init__()
        self.ys = {r: y - i * gap for i, r in enumerate(TIMES)}
        self.tag, self.track, self.fill_, self.num, self.idea = {}, {}, {}, {}, {}
        self.add(T("training time in seconds", 28, DIM).move_to([LANE_X, y + 0.72, 0], aligned_edge=LEFT))
        for i, (r, s) in enumerate(TIMES.items()):
            rank = T(f"\\#{5 - i}", 46, FG).move_to([-6.5, self.ys[r], 0])
            rec = T(f"record {r}", 30, DIM).move_to([-4.85, self.ys[r], 0])
            self.tag[r] = VGroup(rank, rec)
            self.track[r] = Line([LANE_X, self.ys[r] - 0.33, 0], [LANE_X, self.ys[r] + 0.33, 0], color=DIM, stroke_width=3)
            self.fill_[r] = self.bar(r, s if r in done else 0.01)
            self.num[r] = self.number(r, s if r in done else 0)
            if r not in done:
                self.num[r].set_opacity(0)
            self.idea[r] = T(IDEA[r], 28, BG).move_to([LANE_X + 0.25, self.ys[r], 0], aligned_edge=LEFT)
            self.add(self.tag[r], self.track[r], self.fill_[r], self.num[r])
            if r in done:
                self.add(self.idea[r])

    def bar(self, r, s):
        return Rectangle(width=max(s * LANE_U, 0.01), height=0.62, stroke_width=0, fill_color=YELLOW,
                         fill_opacity=0.92).move_to([LANE_X, self.ys[r], 0], aligned_edge=LEFT)

    def number(self, r, s):
        n = DecimalNumber(s, num_decimal_places=1, mob_class=Text, font_size=34, color=YELLOW, unit=None)
        return n.move_to([LANE_X + s * LANE_U + 0.2, self.ys[r], 0], aligned_edge=LEFT)

    def set(self, r, s):
        self.fill_[r].become(self.bar(r, s))
        self.num[r].become(self.number(r, s))

    def race(self, records=None, start=0.0, **kw):
        """Clocks run together and each stops at its own time."""
        records = list(records or TIMES)
        top = max(TIMES[r] for r in records)

        def step(_, a):
            for r in records:
                self.set(r, min(start + a * (top - start), TIMES[r]))
        return UpdateFromAlphaFunc(self, step, rate_func=linear, **kw)

    def move(self, r, a0, a1, **kw):
        return UpdateFromAlphaFunc(self, lambda _, a: self.set(r, a0 + (a1 - a0) * a), **kw)

    def reveal(self, *records):
        for r in records:
            self.add(self.idea[r])
        return LaggedStart(*[FadeIn(self.idea[r], shift=RIGHT * 0.2) for r in records], lag_ratio=0.3)

    def gain(self, r, text):
        """What this record took off the last one, at the end of its bar."""
        return T(text, 34, BG).move_to([LANE_X + TIMES[r] * LANE_U - 0.2, self.ys[r], 0], aligned_edge=RIGHT)


def seat(body, word, size, at):
    """Centre a word sideways but sit it on a common baseline, so a row of words reads level."""
    k = size / 100
    drop = SAG * k if set(word) & set("gpqyj") else 0
    return body.move_to(at).shift(UP * ((body.height - 2 * drop) / 2 - CAP * k / 2))


SAG = T("p", 100).height - T("x", 100).height
CAP = T("h", 100).height


def glow(group, color, part=0, opacity=0.9):
    """Flash a card's box without lifting it over its own label."""
    box, old = group[part], group[part].get_fill_color()

    def step(_, a):
        box.set_fill(interpolate_color(old, ManimColor(color), opacity * there_and_back(a)))
    return UpdateFromAlphaFunc(group, step, rate_func=linear)


def tile(word, color=BLUE, size=38, pad=0.22):
    body = T(word, size)
    box = RoundedRectangle(width=body.width + 2 * pad, height=size / 38 * 0.72, corner_radius=0.13, stroke_color=color,
                           stroke_width=3, fill_color=PANEL, fill_opacity=1)
    return VGroup(box, seat(body, word, size, ORIGIN) if word.isalpha() else body)


WORDS = ["The", "kids", "ran", "to", "the"]


def sentence(y=-3.2, size=38, last=None, color=GREEN):
    row = VGroup(*[tile(w, BLUE, size) for w in WORDS])
    if last:
        row.add(tile(last, color, size))
    return row.arrange(RIGHT, buff=0.18).move_to([0, y, 0])


def note(text="illustrative"):
    return T(text, 26, DIM).to_corner(DR, buff=0.25)


class Stopwatch(VGroup):
    def __init__(self, r=0.5):
        super().__init__()
        face = Circle(radius=r, color=YELLOW, stroke_width=5, fill_color=PANEL, fill_opacity=1)
        knob = Line([0, r, 0], [0, r * 1.28, 0], color=YELLOW, stroke_width=8)
        self.hand = Line(ORIGIN, [0, r * 0.75, 0], color=YELLOW, stroke_width=5)
        self.face = face
        self.add(face, knob, self.hand)

    def spin(self, turns, **kw):
        return Rotate(self.hand, -TAU * turns, about_point=self.face.get_center(), **kw)


def cells(n, color, size=0.27, gap=0.04):
    return VGroup(*[Square(size, stroke_width=0, fill_color=color, fill_opacity=0.9) for _ in range(n)]).arrange(RIGHT, buff=gap)


def finish(self, rec, done, cue, name_cue=None, gain=None, old=None, keep=()):
    """Clear the chapter's picture, then run this record's clock against the earlier ones."""
    lanes = Lanes(done)
    gone = [m for m in self.mobjects if m is not self.camera.frame and m not in keep]
    for m in gone:
        m.clear_updaters()
    self.play(*[FadeOut(m) for m in gone], run_time=0.35)
    self.play(FadeIn(lanes), run_time=0.35)
    self.until(cue)
    self.play(lanes.race([rec]), run_time=1.1)
    self.play(lanes.reveal(rec), run_time=0.4)
    if gain:
        self.play(FadeIn(lanes.gain(rec, gain), scale=0.6), run_time=0.4)
    return lanes
