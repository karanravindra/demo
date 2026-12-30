"""100 real cats, 100 generated cats. BLUE = real, ORANGE = model, RED = crooked, YELLOW = judge, GREEN = right."""
from kit.stage import *

rng = np.random.default_rng(4)
REAL_BAD = set(rng.choice(100, 10, replace=False).tolist())
MODEL_BAD = set(rng.choice(100, 40, replace=False).tolist())
LEAN = rng.choice([-1, 1], 100) * rng.uniform(0.45, 0.75, 100)
BIG, SMALL = 1.0, 0.62
LEFT_X, RIGHT_X, Y = -3.6, 3.6, -0.25


def place(i, side, size=BIG):
    x = (LEFT_X if side == "real" else RIGHT_X) if size == BIG else (-5.0 if side == "real" else 5.0)
    return np.array([x + (i % 10 - 4.5) * 0.63 * size, Y - (i // 10 - 4.5) * 0.58 * size, 0])


def icon(color, lean=0.0, size=1.0):
    head = Ellipse(width=2, height=1.6)
    ears = [Polygon([s * 0.97, 0.1, 0], [s * 0.9, 1.25, 0], [s * 0.2, 0.7, 0]) for s in (-1, 1)]
    skin = VGroup(*ears, head).set_stroke(width=0).set_fill(RED if lean else color, 1)
    eyes = VGroup(*[Ellipse(width=0.26, height=0.42).move_to([s * 0.42, 0.12, 0]) for s in (-1, 1)],
                  Triangle().scale(0.11).rotate(PI).move_to([0, -0.24, 0])).set_stroke(width=0).set_fill(BG, 1)
    return VGroup(skin, eyes).scale(0.235 * size, about_point=ORIGIN).rotate(lean, about_point=ORIGIN)


def cat(i, side, bad, size=BIG, at=None):
    """Cat i, standing in cell `at` (its own cell by default)."""
    color = BLUE if side == "real" else ORANGE
    return icon(color, LEAN[i] if i in bad else 0, size).move_to(place(i if at is None else at, side, size))


def herd(side, bad, size=BIG, tidy=False):
    cells = cell_of(side) if tidy else range(100)
    return VGroup(*[cat(i, side, bad, size, cells[i]) for i in range(100)])


def cell_of(side):
    """Tidy order: even cats first, crooked ones in the bottom rows."""
    bad = REAL_BAD if side == "real" else MODEL_BAD
    order = sorted(range(100), key=lambda i: (i in bad, i))
    return [order.index(i) for i in range(100)]


def turn(cats, ids, side, bad, **kw):
    """Animations that make these cats crooked or even, where they stand."""
    out = []
    for i in ids:
        new = icon(BLUE if side == "real" else ORANGE, LEAN[i] if i in bad else 0).move_to(cats[i])
        out.append(Transform(cats[i], new, **kw))
    return out


def hop(cats, height=0.16):
    return LaggedStart(*[c.animate(rate_func=there_and_back).shift(UP * height) for c in cats], lag_ratio=0.12)


def title(side):
    name, color, x = ("real photos", BLUE, LEFT_X) if side == "real" else ("the model's cats", ORANGE, RIGHT_X)
    return T(name, 42, color).move_to([x - 2.95, 3.3, 0], aligned_edge=LEFT)


class Count(VGroup):
    """'40 crooked', following a ValueTracker."""

    def __init__(self, tracker, side):
        super().__init__()
        x = (LEFT_X if side == "real" else RIGHT_X) + 2.95
        word = T("crooked", 38, RED).move_to([x, 3.3, 0], aligned_edge=RIGHT)
        num = Integer(round(tracker.get_value()), mob_class=Text, font_size=46, color=RED)
        spot = word.get_left() + LEFT * 0.2
        num.move_to(spot, aligned_edge=RIGHT)
        num.add_updater(lambda m: m.set_value(round(tracker.get_value())).move_to(spot, aligned_edge=RIGHT))
        self.add(num, word)


def toy():
    return T("toy numbers", 28, DIM).to_corner(DR, buff=0.22)


def ratio(a, b, value):
    """a/b with real in blue and model in orange, then '= value'."""
    left = VGroup(T(a, 44, BLUE), T("\\/", 44, DIM), T(b, 44, ORANGE)).arrange(RIGHT, buff=0.14)
    return VGroup(left, T(f"\\= {value}", 48, GREEN)).arrange(RIGHT, buff=0.3)


UNIT = 0.026  # bar length per cat
ROW = {"even": (0.85, 90, 60), "crooked": (-1.75, 10, 40)}


def scales(kind):
    """One row of the judge's evidence: face, blue bar, orange bar and their counts."""
    y, a, b = ROW[kind]
    left, w1, w2 = -1.75, a * UNIT, b * UNIT
    face = icon(FG, 0 if kind == "even" else 0.6, 1.5).move_to([-2.45, y, 0])
    blue, orange = [Rectangle(width=w, height=0.75, stroke_width=0, fill_color=c, fill_opacity=1).move_to([x, y, 0])
                    for w, c, x in ((w1, BLUE, left + w1 / 2), (w2, ORANGE, left + w1 + w2 / 2))]
    return VGroup(face, blue, orange, T(str(a), 34, BLUE).next_to(blue, UP, buff=0.12),
                  T(str(b), 34, ORANGE).next_to(orange, UP, buff=0.12))


def odds(kind):
    y, a, b = ROW[kind]
    return ratio(str(a), str(b), "1.5" if kind == "even" else "0.25").move_to([-1.75, y - 0.95, 0], aligned_edge=LEFT)


def judge_box():
    return card("judge", YELLOW, width=2.6, height=1.1, size=46).move_to([0, 2.9, 0])


def small_heads():
    return VGroup(title("real").scale(0.85).move_to([-5, 2.1, 0]), title("model").scale(0.85).move_to([5, 2.1, 0]))
