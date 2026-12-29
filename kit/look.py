"""The house style: palette, type and the building blocks most explainers need."""

from manim import *

BG = "#0d1117"
PANEL = "#161b22"
FG = "#ece6e2"
DIM = "#7d8590"
# Give each colour ONE meaning per video, and keep it.
BLUE = "#58c4dd"
YELLOW = "#ffd866"
GREEN = "#83c167"
RED = "#fc6255"
PURPLE = "#b189c6"
ORANGE = "#f0a35e"

config.background_color = BG

_FONT = '#set text(font: "New Computer Modern")'


def _tag(mob, source, size):
    # Lets the layout checks find text, name it in warnings, and spot it being scaled too small.
    mob.kit_text, mob.kit_size, mob.kit_height = source, size, mob.height
    return mob


def T(text, size=40, color=FG):
    """Prose, in Typst markup. `\\\\ ` breaks a line, `$...$` is inline math."""
    return _tag(Typst(text, font_size=size, color=color, typst_preamble=_FONT), text, size)


def M(math, size=54, color=FG):
    """Display math in Typst syntax. Label parts as {{ x : name }} to colour or animate them."""
    # Manim ignores {{ labels }} inside literal [ ], so spell balanced brackets out.
    if "#" not in math and math.count("[") == math.count("]"):
        math = math.replace("[", " lr(bracket.l ").replace("]", " bracket.r) ")
    return _tag(MathTypst(math, font_size=size, color=color), math, size)


def paint(eq, **colors):
    """Colour labelled parts: paint(eq, r=YELLOW). A misspelled label raises KeyError."""
    for label, color in colors.items():
        eq.select(label).set_color(color)
    return eq


def heading(text):
    title = T(text, 44).to_edge(UP, buff=0.4)
    rule = Line(LEFT, RIGHT, color=BLUE, stroke_width=2).set_width(title.width + 0.4).next_to(title, DOWN, buff=0.14)
    return VGroup(title, rule)


def card(content, color=BLUE, width=None, height=None, size=34, pad=0.35):
    """A rounded box around text or any mobject. card[0] is the box, card[1] the content."""
    body = T(content, size) if isinstance(content, str) else content
    if width and body.width > width - 2 * pad:
        body.scale_to_fit_width(width - 2 * pad)
    box = RoundedRectangle(width=width or body.width + 2 * pad, height=height or body.height + 2 * pad,
                           corner_radius=0.18, stroke_color=color, stroke_width=3,
                           fill_color=PANEL, fill_opacity=1).move_to(body)
    return VGroup(box, body)


def dim(*mobs, to=0.25):
    """Animations that push mobjects into the background.

    Use this instead of .animate.set_opacity(), which turns unfilled and tinted shapes solid.
    """
    return [m.animate.fade(1 - to) for m in mobs]


def code(source, size=26, colors=None):
    """Monospaced lines as a VGroup; colors maps line number (from 0) to a colour."""
    lines = source.strip("\n").split("\n")
    rows = VGroup()
    for i, line in enumerate(lines):
        row = Text(line.lstrip() or ".", font="Menlo", font_size=size, color=(colors or {}).get(i, FG))
        if not line.strip():
            row.set_opacity(0)
        row.shift(RIGHT * (len(line) - len(line.lstrip())) * size * 0.0081 - row.get_left() * RIGHT)
        row.set_y(-i * size * 0.0185)
        rows.add(_tag(row, line, size) if line.strip() else row)
    return rows.center()


class Bars(VGroup):
    """Labelled bars on a baseline, positive or negative.

    bars = Bars([.3, .5, .2], names=["A", "B", "C"], unit=4)
    self.play(*bars.to([.1, .8, .1]))                     # animate to new values
    bars.follow(lambda: policy(beta.get_value()))         # or track a ValueTracker
    bars.place(-3, -1)                                    # put the baseline at x=-3, y=-1
    Pass `low` = the most negative value it will ever show, so names stay clear of the bars.
    """

    def __init__(self, values, names=None, color=BLUE, unit=3.0, width=0.5, gap=0.25, low=None,
                 label=None, fmt=None):
        super().__init__()
        n, self.unit, self.bar_width, self.color_ = len(values), unit, width, color
        self.xs = [(i - (n - 1) / 2) * (width + gap) for i in range(n)]
        half = n * (width + gap) / 2 + 0.1
        self.base = Line(LEFT * half, RIGHT * half, color=DIM, stroke_width=2)
        self.add(self.base)
        self.bars = VGroup(*[self.bar(i, v) for i, v in enumerate(values)])
        self.add(self.bars)
        floor = min(0, *values, low if low is not None else 0) * unit
        self.names = VGroup(*[T(s, 32, DIM).move_to([x, floor - 0.35, 0]) for s, x in zip(names or [], self.xs)])
        self.add(self.names)
        self.values = VGroup()
        if fmt:
            self.values.add(*[T(fmt(v), 32, color).next_to(b, UP if v >= 0 else DOWN, buff=0.12)
                              for v, b in zip(values, self.bars)])
            self.add(self.values)
        if label is not None:
            self.label = (T(label, 34, color) if isinstance(label, str) else label)
            self.label.move_to([0, floor - (0.95 if names else 0.35), 0])
            self.add(self.label)

    def place(self, x, y):
        """Move so the baseline is centred at (x, y), whatever the bars' heights are."""
        return self.shift(np.array([x, y, 0]) - self.base.get_center())

    def color_of(self, i):
        return self.color_[i] if isinstance(self.color_, (list, tuple)) else self.color_

    def bar(self, i, value):
        h = max(abs(value) * self.unit, 0.015)
        r = Rectangle(width=self.bar_width, height=h, stroke_width=0, fill_color=self.color_of(i), fill_opacity=0.9)
        return r.move_to(self.base.get_center() + np.array([self.xs[i], (h if value >= 0 else -h) / 2, 0]))

    def to(self, values):
        return [Transform(b, self.bar(i, v)) for i, (b, v) in enumerate(zip(self.bars, values))]

    def follow(self, values):
        for i, b in enumerate(self.bars):
            b.add_updater(lambda m, i=i: m.become(self.bar(i, values()[i])))
        return self

    def unfollow(self):
        for b in self.bars:
            b.clear_updaters()
        return self


class Slider(VGroup):
    """An on-screen control bound to a ValueTracker: move the tracker and the knob follows.

    beta = ValueTracker(8)
    self.add(Slider(beta, 0.2, 8, "beta"))
    self.play(beta.animate.set_value(0.5), run_time=0.7 * t)
    """

    def __init__(self, tracker, low, high, name, color=PURPLE, width=4.0, digits=2):
        super().__init__()
        track = Line(LEFT * width / 2, RIGHT * width / 2, color=DIM, stroke_width=5)
        fill = Line(ORIGIN, RIGHT, color=color, stroke_width=5)
        knob = Dot(radius=0.14, color=color)
        label = M(name, 48, color).next_to(track, LEFT, buff=0.35)
        number = DecimalNumber(tracker.get_value(), num_decimal_places=digits, font_size=42, color=color,
                               mob_class=Text).next_to(track, RIGHT, buff=0.35)
        self.add(track, fill, knob, label, number)

        def follow(_):
            share = min(max((tracker.get_value() - low) / (high - low), 0.001), 1)
            knob.move_to(track.point_from_proportion(share))
            fill.put_start_and_end_on(track.get_start(), knob.get_center())
            at = number.get_left()
            number.set_value(tracker.get_value()).move_to(at, aligned_edge=LEFT)

        follow(None)
        self.add_updater(follow)


class Curve(VGroup):
    """A plotted function with a dot that rides it as a ValueTracker changes."""

    def __init__(self, fn, x_range, y_range, tracker=None, color=YELLOW, width=6.0, height=3.2, x_label=None,
                 y_label=None):
        super().__init__()
        self.axes = Axes(x_range=x_range, y_range=y_range, x_length=width, y_length=height,
                         axis_config={"color": DIM, "include_tip": False, "stroke_width": 2})
        self.line = self.axes.plot(fn, color=color, stroke_width=5)
        self.add(self.axes, self.line)
        if x_label:
            self.add(T(x_label, 30, DIM).next_to(self.axes, DOWN, buff=0.2))
        if y_label:
            self.add(T(y_label, 30, DIM).next_to(self.axes, UP, buff=0.15))
        if tracker is not None:
            self.dot = Dot(radius=0.11, color=FG)
            self.dot.add_updater(lambda d: d.move_to(self.axes.c2p(tracker.get_value(), fn(tracker.get_value()))))
            self.dot.update()
            self.add(self.dot)


def flow(start, end, color=BLUE, count=6, run_time=1.5):
    """Dots streaming from one mobject to another: data moving through a system."""
    path = Line(start.get_center(), end.get_center())
    path = Line(start.get_boundary_point(path.get_unit_vector()), end.get_boundary_point(-path.get_unit_vector()))
    dots = [Dot(path.get_start(), radius=0.07, color=color) for _ in range(count)]
    return LaggedStart(*[Succession(FadeIn(d, run_time=0.05), MoveAlongPath(d, path, run_time=0.6),
                                    FadeOut(d, run_time=0.05)) for d in dots], lag_ratio=0.25, run_time=run_time)
