"""The toy world shared by every chapter: one axis, two Gaussian hills, and cartoon cats.

Colours: BLUE = real data, ORANGE = the model, YELLOW = reward/judge, PURPLE = lambda,
RED = error, GREEN = good outcome.

The numbers follow Proposition D.1 of the paper: data N(0, TAU^2), a flow with x_t = t x_1 + (1-t) x_0,
and a velocity error of constant size ROOT_EPS under the training marginals.
"""
from kit.stage import *

TAU = 0.3  # spread of the real data
ROOT_EPS = 0.45  # size of the per-step error
SX, SY = 2.5, 1.75  # scene units per unit of lopsidedness / of density
GRID = np.linspace(-2.6, 2.6, 261)

_t = np.linspace(0, 1, 2001)
_rho = np.sqrt((_t * TAU) ** 2 + (1 - _t) ** 2)
_int = np.concatenate([[0], np.cumsum((1 / _rho[1:] + 1 / _rho[:-1]) / 2 * np.diff(_t))])


def rho(t):
    """Spread of the correct path at time t."""
    return np.interp(t, _t, _rho)


def growth(t, root_eps=ROOT_EPS):
    """How much wider the model's own rollout is than the correct path at time t."""
    return np.exp(root_eps * np.interp(t, _t, _int))


WIDE = float(TAU * growth(1))  # spread of the model's pictures


def pdf(x, s):
    return np.exp(-(np.asarray(x) ** 2) / (2 * s * s)) / (s * np.sqrt(2 * np.pi))


def tilted(lam):
    """Spread of p * exp(lam * log(q/p)), which stays Gaussian."""
    return (WIDE ** -2 + lam * (TAU ** -2 - WIDE ** -2)) ** -0.5


def reward(x):
    return np.log(pdf(x, TAU) / pdf(x, WIDE))


def hill(s, color, y0=-1.35, sy=SY, sx=SX, fill=0.28, x0=0.0, up=1):
    xs = GRID
    pts = [[x0 + sx * x, y0 + up * sy * h, 0] for x, h in zip(xs, pdf(xs, s))]
    shape = VMobject(stroke_color=color, stroke_width=5, fill_color=color, fill_opacity=fill)
    shape.set_points_as_corners([*pts, pts[0]])
    return shape


def live_hill(spread, color, **kw):
    return always_redraw(lambda: hill(spread(), color, **kw))


def axis(y0=-1.35, sx=SX, x0=0.0, name="lopsidedness"):
    line = Line([x0 - 2.65 * sx, y0, 0], [x0 + 2.65 * sx, y0, 0], color=DIM, stroke_width=3)
    out = VGroup(line)
    if name:
        out.add(T(name, 28, DIM).next_to(line.get_end(), UP, buff=0.12).align_to(line, RIGHT))
    return out


def cat(x=0.0, size=1.0, color=FG):
    """A cat's face. x = 0 is even; the further from 0, the more crooked."""
    x = 1.5 * np.tanh(x / 1.5)  # keep extreme cats on the page

    def bend(p):
        a, b, _ = p
        return np.array([a + 0.20 * x * b * min(abs(b), 0.8), b + 0.34 * x * a + 0.08 * abs(x) * a * a, 0])

    w = 3.0 * min(1.3, max(0.55, size))
    head = Ellipse(width=2.0, height=1.65, color=color, stroke_width=w, fill_color=PANEL, fill_opacity=1)
    ears = [Polygon([s * 0.93, 0.35, 0], [s * 0.86, 1.25 + 0.10 * s * x, 0], [s * 0.25, 0.78, 0], color=color,
                    stroke_width=w, fill_color=PANEL, fill_opacity=1) for s in (-1, 1)]
    eyes = [Ellipse(width=0.24 * (1 + 0.45 * s * np.tanh(x)), height=0.36 * (1 + 0.45 * s * np.tanh(x)),
                    stroke_width=0, fill_color=color, fill_opacity=1)
            .move_to([s * 0.4, 0.16 + 0.12 * s * x, 0]) for s in (-1, 1)]
    nose = Polygon([-0.1, -0.12, 0], [0.1, -0.12, 0], [0, -0.24, 0], stroke_width=0, fill_color=color, fill_opacity=1)
    mouth = [ArcBetweenPoints([0, -0.24, 0], [s * 0.3, -0.36, 0], angle=s * 1.7, color=color, stroke_width=w)
             for s in (-1, 1)]
    whiskers = [Line([s * 0.55, -0.12 + 0.1 * d, 0], [s * 1.3, -0.14 + 0.26 * d, 0], color=color,
                     stroke_width=0.7 * w) for s in (-1, 1) for d in (-1, 1)]
    face = VGroup(*ears, head, *eyes, nose, *mouth, *whiskers)
    for part in face:
        part.apply_function(bend)
    return face.scale(size, about_point=ORIGIN)


# A fixed row of seven draws from the model (evenly spaced quantiles, shuffled).
DRAWS = np.array([0.37, -1.47, 0.0, 1.47, -0.79, 0.79, -0.37])


def cat_row(spread, y=-2.75, size=0.62, color=ORANGE, gap=1.9):
    """Seven cats whose lopsidedness follows a spread."""
    return VGroup(*[cat(z * spread, size, color).shift([(i - 3) * gap, y, 0]) for i, z in enumerate(DRAWS)])


def live_cats(spread, **kw):
    return always_redraw(lambda: cat_row(spread(), **kw))


def toy_tag():
    return T("toy example", 28, DIM).to_corner(UR, buff=0.35)
