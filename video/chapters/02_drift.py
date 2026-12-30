from kit.stage import *
from video.shared import *

TOP, LAND, FLOOR = 2.9, -0.75, -3.3  # noise, finished pictures, base of the hill below them
STARTS = np.array([-2.0, -1.45, -1.0, -0.65, -0.32, 0.0, 0.32, 0.65, 1.0, 1.45, 2.0])


def path(x0, e=0.0, end=1.0, color=BLUE, width=3, opacity=1.0):
    """An exact rollout: x_t = rho(t) * growth(t) * x_0."""
    ts = np.linspace(0, max(end, 0.01), 70)
    pts = [[SX * x0 * rho(t) * growth(t, e), TOP + (LAND - TOP) * t, 0] for t in ts]
    return VMobject(stroke_color=color, stroke_width=width, stroke_opacity=opacity).set_points_as_corners(pts)


def spot(x0, t, e=0.0):
    return np.array([SX * x0 * rho(t) * growth(t, e), TOP + (LAND - TOP) * t, 0])


class Chapter(Narrated):
    def construct(self):
        clock, e = ValueTracker(0), ValueTracker(0)
        noise = Line([-6.4, TOP, 0], [6.4, TOP, 0], color=DIM, stroke_width=3)
        land = Line([-6.4, LAND, 0], [6.4, LAND, 0], color=DIM, stroke_width=3)
        noise_name = T("noise", 36, DIM).next_to(noise, UP, buff=0.1).align_to(noise, LEFT)
        land_name = T("finished pictures", 36, DIM).next_to(land, DOWN, buff=0.14).align_to(land, LEFT)
        real = hill(TAU, BLUE, y0=FLOOR, sy=1.6)
        paths = always_redraw(lambda: VGroup(*[path(x, 0, clock.get_value()) for x in STARTS]))
        dots = always_redraw(lambda: VGroup(*[Dot(spot(x, clock.get_value()), radius=0.09, color=FG) for x in STARTS]))

        with self.beat("walk") as t:
            self.play(FadeIn(noise, noise_name, dots, land, land_name), run_time=0.17 * t)
            self.add(paths, dots)
            self.play(clock.animate.set_value(1), run_time=0.6 * t)
            self.play(FadeIn(real), run_time=0.15 * t)

        paths.clear_updaters()
        dots.clear_updaters()
        with self.beat("exam") as t:
            self.play(FadeOut(dots), *dim(paths, to=0.4), run_time=0.3)
            each = (t - 0.3) / 4
            for x0, at in ((-1.45, 0.25), (1.0, 0.5), (-1.0, 0.4), (1.45, 0.15)):
                here, there = spot(x0, at), spot(x0, at + 0.36)
                # The step the model takes from a correct point, off by the same small push outward.
                off = there + RIGHT * SX * x0 * ROOT_EPS * 0.36
                right = Arrow(here, there, buff=0, color=BLUE, stroke_width=7, max_tip_length_to_length_ratio=0.22)
                wrong = Arrow(here, off, buff=0, color=ORANGE, stroke_width=7, max_tip_length_to_length_ratio=0.22)
                gap = Line(there, off, color=RED, stroke_width=8)
                dot = Dot(here, radius=0.13, color=FG)
                self.play(FadeIn(dot, scale=2), run_time=0.2 * each)
                self.play(GrowArrow(right), GrowArrow(wrong), run_time=0.3 * each)
                self.play(Create(gap), run_time=0.15 * each)
                self.wait(0.15 * each)
                self.play(FadeOut(dot, right, wrong, gap), run_time=0.2 * each)

        with self.beat("alone") as t:
            x0 = 1.0
            clock.set_value(0)
            twin = always_redraw(lambda: path(x0, 0, clock.get_value(), BLUE, 6))
            lone = always_redraw(lambda: path(x0, ROOT_EPS, clock.get_value(), ORANGE, 6))
            heads = always_redraw(lambda: VGroup(Dot(spot(x0, clock.get_value()), radius=0.13, color=BLUE),
                                                 Dot(spot(x0, clock.get_value(), ROOT_EPS), radius=0.13, color=ORANGE)))
            good = T("correct path", 36, BLUE).add_updater(
                lambda m: m.next_to(spot(x0, clock.get_value()), LEFT, buff=0.3))
            solo = T("on its own", 36, ORANGE).add_updater(
                lambda m: m.next_to(spot(x0, clock.get_value(), ROOT_EPS), RIGHT, buff=0.3))
            self.play(FadeOut(paths), FadeIn(twin, lone, heads, good, solo), run_time=0.35)
            self.play(clock.animate.set_value(0.8), run_time=0.95 * t + 0.6, rate_func=linear)

        with self.beat("fan") as t:
            for m in (good, solo):
                m.clear_updaters()
            self.play(clock.animate.set_value(1), FadeOut(good, solo), run_time=0.2 * t)
            fans = always_redraw(lambda: VGroup(*[path(x, e.get_value(), 1, ORANGE, 4) for x in STARTS]))
            ends = always_redraw(lambda: VGroup(*[Dot(spot(x, 1, e.get_value()), radius=0.09, color=ORANGE)
                                                  for x in STARTS]))
            model = always_redraw(lambda: hill(TAU * growth(1, e.get_value()), ORANGE, y0=FLOOR, sy=1.6))
            slider = Slider(e, 0, ROOT_EPS, '"error per step"', color=RED, width=2.4).move_to([2.6, 3.4, 0])
            self.play(FadeOut(twin, lone, heads), FadeIn(fans, ends, model, slider), run_time=0.12 * t)
            self.play(e.animate.set_value(ROOT_EPS), run_time=0.62 * t)

        with self.beat("climb") as t:
            self.clear_all(0.35)
            now = ValueTracker(0.0)
            axes = Axes(x_range=[0, 1, 1], y_range=[0, 7.5, 10], x_length=9.6, y_length=5.0,
                        axis_config={"color": DIM, "include_tip": False, "stroke_width": 3}).move_to([-0.9, 0.1, 0])
            left = T("noise", 34, DIM).next_to(axes.c2p(0, 0), DOWN, buff=0.25)
            right = T("picture", 34, DIM).next_to(axes.c2p(1, 0), DOWN, buff=0.25)
            ylab = T("error per step (squared)", 34, DIM).next_to(axes, UP, buff=0.15).align_to(axes, LEFT)

            def trace(fn, color):
                def make():
                    ts = np.linspace(0, max(now.get_value(), 0.005), 90)
                    line = VMobject(stroke_color=color, stroke_width=7)
                    line.set_points_as_corners([axes.c2p(a, fn(a)) for a in ts])
                    return VGroup(line, Dot(line.get_end(), radius=0.12, color=color))
                return always_redraw(make)

            flat = trace(lambda a: 1.0, BLUE)
            climb = trace(lambda a: float(growth(a)) ** 2, RED)
            exam = T("training exam", 36, BLUE).move_to([axes.c2p(0.42, 0)[0], axes.c2p(0, 0.5)[1], 0])
            own = T("the model's\\ own path", 36, RED).next_to(axes.c2p(1, 6.2), RIGHT, buff=0.3)
            tag = toy_tag()
            self.play(FadeIn(axes, left, right, ylab, flat, climb, tag), run_time=0.4)
            self.play(now.animate.set_value(1), FadeIn(exam), run_time=0.7 * t)
            self.play(FadeIn(own), run_time=0.4)
        self.clear_all()
