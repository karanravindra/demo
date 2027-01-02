"""The marble world. BLUE = real data, ORANGE = marbles/model, GREEN = ground (energy), RED = mismatch, PURPLE = second energy."""
import importlib.util
import pathlib

from kit.stage import *

_spec = importlib.util.spec_from_file_location("toy", pathlib.Path(__file__).with_name("toy.py"))
toy = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(toy)
RUNS = np.load(pathlib.Path(__file__).with_name("toy.npz"))
ONE, MANY, FLAT = RUNS["one"], RUNS["many"], np.zeros(len(toy.C))

SX = 2.05                       # screen units per data unit
GROUND, RISE = -2.75, 0.4        # valley height, screen units per unit of energy
SHELF, TALL = 0.95, 1.35        # baseline of the density plot, units per unit of density
GX = np.linspace(-3.25, 3.25, 131)
KX = np.linspace(-3.25, 3.25, 111)
MARBLES = 50
R = 0.1
DATA = sum(p * np.exp(-(KX - m) ** 2 / (2 * toy.SD ** 2)) / (toy.SD * np.sqrt(2 * np.pi))
           for m, p in zip(toy.MU, (toy.P, 1 - toy.P)))
REAL = np.sort(toy.data(4000, np.random.default_rng(77)))


def heights(w, x):
    e, floor = toy.energy(w, x), toy.energy(w, GX).min()
    return GROUND + RISE * 11 * (1 - np.exp((floor - e) / 11))  # tall peaks are squashed to fit


def density(x, h=0.07):
    hist, _ = np.histogram(x, bins=len(KX), range=(KX[0] - 0.03, KX[-1] + 0.03), density=True)
    step = KX[1] - KX[0]
    j = np.arange(-8, 9) * step
    g = np.exp(-j ** 2 / (2 * h * h))
    return np.convolve(hist, g / g.sum(), mode="same")


class World:
    """One or more landscapes with the same marbles and the same noise; trackers `m` (which landscape) and `k` (step)."""

    def __init__(self, weights, steps, k=0, m=0, seed=8):
        self.w = np.array(weights)
        self.k, self.m = ValueTracker(k), ValueTracker(m)
        self.px, self.dens, self.miss = [], [], []
        for w in self.w:
            path = toy.roll(w, np.random.default_rng(seed).standard_normal(3000), steps, np.random.default_rng(seed + 1))
            self.px.append(path[:, :MARBLES])
            self.dens.append([density(x) for x in path])
            self.miss.append([np.abs(np.sort(x) - np.interp(np.linspace(0, 1, len(x)), np.linspace(0, 1, len(REAL)), REAL)).mean()
                              for x in path])
        self.px, self.dens, self.miss = map(np.array, (self.px, self.dens, self.miss))
        self.lean = ValueTracker(0)
        self.push = np.zeros(MARBLES)
        self.land = VMobject(stroke_color=GREEN, stroke_width=5, fill_color=GREEN, fill_opacity=0.16)
        self.land.add_updater(self._land).update()
        self.marbles = VGroup(*[Dot(radius=R, color=ORANGE).set_stroke(BG, 1) for _ in range(MARBLES)])
        self.marbles.add_updater(self._marbles).update()
        self.blue = self._shape(DATA).set_stroke(BLUE, 2).set_fill(BLUE, 0.4)
        self.pile = VMobject(stroke_color=ORANGE, stroke_width=5)
        self.pile.add_updater(lambda p: p.set_points_as_corners(self._points(self.mix(self.dens)))).update()
        self.shelf = Line([-6.65, SHELF, 0], [6.65, SHELF, 0], color=DIM, stroke_width=2)
        self.note = T("toy example in one dimension", 28, DIM).move_to([0, -3.62, 0])
        self.steps = self._steps()
        self.meter = self._meter()

    def mix(self, table):
        """Interpolate a [landscape][step] table at the current trackers."""
        m, k = self.m.get_value(), self.k.get_value()
        i, j = min(int(m), len(table) - 1), min(int(k), len(table[0]) - 1)
        i2, j2 = min(i + 1, len(table) - 1), min(j + 1, len(table[0]) - 1)
        a, b = m - i, k - j
        return ((1 - a) * ((1 - b) * table[i][j] + b * table[i][j2]) + a * ((1 - b) * table[i2][j] + b * table[i2][j2]))

    def weights(self):
        m = self.m.get_value()
        i = min(int(m), len(self.w) - 1)
        return (1 - (m - i)) * self.w[i] + (m - i) * self.w[min(i + 1, len(self.w) - 1)]

    def _points(self, d):
        return np.column_stack([KX * SX, SHELF + TALL * d, 0 * KX])

    def _shape(self, d):
        p = self._points(d)
        return VMobject().set_points_as_corners([[p[0][0], SHELF, 0], *p, [p[-1][0], SHELF, 0], [p[0][0], SHELF, 0]])

    def _land(self, land):
        y = heights(self.weights(), GX)
        top = np.column_stack([GX * SX, y, 0 * GX])
        land.set_points_as_corners([*top, [6.66, GROUND - 0.5, 0], [-6.66, GROUND - 0.5, 0], top[0]])

    def spot(self, x):
        x = np.clip(x, -3.2, 3.2)
        return np.column_stack([x * SX, heights(self.weights(), x) + R, 0 * x])

    def _marbles(self, group):
        for dot, p in zip(group, self.spot(self.mix(self.px) + self.lean.get_value() * self.push)):
            dot.move_to(p)

    def _steps(self):
        word = T("step", 40, DIM).move_to([-5.9, 3.4, 0])
        num = Integer(0, mob_class=Text, font_size=46, color=FG)
        num.add_updater(lambda n: n.set_value(round(self.k.get_value())).next_to(word, RIGHT, buff=0.22)).update()
        return VGroup(word, num)

    def _meter(self):
        word = T("mismatch", 36, RED).move_to([2.55, 3.4, 0])
        bar = Rectangle(width=1, height=0.34, stroke_width=0, fill_color=RED, fill_opacity=1)

        def follow(b):
            b.stretch_to_fit_width(max(0.05, 3.9 * float(self.mix(self.miss)))).move_to([3.75, 3.4, 0], aligned_edge=LEFT)
        bar.add_updater(follow).update()
        return VGroup(word, bar)

    def ground(self):
        return [self.land, self.marbles, self.note]

    def plot(self):
        return [self.shelf, self.blue, self.pile]

    def all(self):
        return [*self.ground(), *self.plot(), self.steps, self.meter]


def glide(tracker, value, t, rate=smooth):
    return tracker.animate(run_time=t, rate_func=rate).set_value(value)


def name_tag(text, color=FG, at=(0, 3.4, 0), size=42):
    return T(text, size, color).move_to(at)
