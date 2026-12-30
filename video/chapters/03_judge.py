from kit.stage import *
from video.shared import *

BASE = -2.6  # hills sit low here so the reward curve has room above them
ZERO, RY = 1.75, 0.27  # height of reward = 0, and scene units per unit of reward


class Chapter(Narrated):
    def construct(self):
        spots = [-4.6, -1.55, 1.55, 4.6]
        offs = [0.1, -1.1, 0.55, 1.3]
        faces = VGroup(*[cat(o, 1.1, ORANGE).move_to([x, -1.2, 0]) for x, o in zip(spots, offs)])
        slots = VGroup(*[RoundedRectangle(width=0.8, height=2.6, corner_radius=0.12, color=YELLOW, stroke_width=3)
                         .move_to([x, 1.65, 0]) for x in spots])

        with self.beat("feedback") as t:
            self.play(LaggedStart(*[FadeIn(f, shift=UP * 0.8, scale=0.4) for f in faces], lag_ratio=0.35),
                      run_time=0.45 * t)
            self.play(LaggedStart(*[Create(s) for s in slots], lag_ratio=0.2), run_time=0.25 * t)
            asks = VGroup(*[T("?", 64, YELLOW).move_to(s) for s in slots])
            self.play(LaggedStart(*[FadeIn(a, scale=1.6) for a in asks], lag_ratio=0.2), run_time=0.25 * t)

        with self.beat("people") as t:
            clock = ValueTracker(0)
            mean = [0.75, 0.35, 0.62, 0.3]

            def level(i):
                a = clock.get_value()
                return mean[i] + 0.2 * np.sin(2.1 * a + 1.9 * i) * np.cos(1.3 * a + i)

            def fill():
                out = VGroup()
                for i, s in enumerate(slots):
                    h = 2.4 * min(1, max(0.05, level(i)))
                    out.add(Rectangle(width=0.62, height=h, stroke_width=0, fill_color=YELLOW, fill_opacity=0.85)
                            .move_to([s.get_x(), s.get_bottom()[1] + 0.1 + h / 2, 0]))
                return out

            bars = always_redraw(fill)
            self.play(FadeOut(asks), run_time=0.3)
            self.play(FadeIn(bars), run_time=0.3)
            self.play(clock.animate.set_value(7), run_time=max(1, 0.98 * t - 0.6), rate_func=linear)

        with self.beat("judge") as t:
            bars.clear_updaters()
            self.play(FadeOut(faces, slots, bars), run_time=0.3)
            box = card("judge", YELLOW, width=3.0, height=1.6, size=52).move_to([0, 0.6, 0]).set_z_index(5)
            bins = VGroup(T("real", 42, BLUE).move_to([-4.2, -3.4, 0]), T("model", 42, ORANGE).move_to([4.2, -3.4, 0]))
            self.play(FadeIn(box, bins), run_time=0.3)
            queue = [(0.1, BLUE), (1.2, ORANGE), (-0.2, BLUE), (-0.9, ORANGE), (0.25, BLUE), (1.4, ORANGE)]
            slot = {BLUE: 0, ORANGE: 0}
            flights = []
            for off, color in queue:
                face = cat(off, 0.62, FG).move_to([0, 2.9, 0])
                side = -1 if color == BLUE else 1
                goal = [side * (2.5 + 1.75 * slot[color]), -2.2, 0]
                slot[color] += 1
                sorted_face = cat(off, 0.62, color).move_to(goal)
                flights.append(Succession(FadeIn(face, shift=DOWN * 0.3, run_time=0.25),
                                          face.animate(run_time=0.35).move_to([0, 0.6, 0]).scale(0.3),
                                          ReplacementTransform(face, sorted_face, run_time=0.5)))
            self.play(LaggedStart(*flights, lag_ratio=0.42), run_time=max(1.5, 0.98 * t - 0.6))

        p = ValueTracker(-1.3)
        real, model = hill(TAU, BLUE, y0=BASE, sy=1.9), hill(WIDE, ORANGE, y0=BASE, sy=1.9)
        line, tag = axis(BASE), toy_tag()

        def probe():
            x = p.get_value()
            hq, hp = 1.9 * float(pdf(x, TAU)), 1.9 * float(pdf(x, WIDE))
            at = SX * x
            return VGroup(
                Line([at, BASE - 0.1, 0], [at, BASE + max(hq, hp) + 0.2, 0], color=FG, stroke_width=2),
                Line([at - 0.09, BASE, 0], [at - 0.09, BASE + max(hq, 0.02), 0], color=BLUE, stroke_width=11),
                Line([at + 0.09, BASE, 0], [at + 0.09, BASE + hp, 0], color=ORANGE, stroke_width=11),
                cat(x, 0.36, FG).move_to([at, BASE - 0.55, 0]))

        stick = always_redraw(probe)
        with self.beat("probe") as t:
            self.clear_all(0.35)
            names = VGroup(T("real", 38, BLUE).move_to([1.35, -0.5, 0]), T("model", 38, ORANGE).move_to([3.3, -1.75, 0]))
            self.play(FadeIn(line, real, model, tag, names), run_time=0.5)
            self.play(FadeIn(stick), run_time=0.3)
            self.play(p.animate.set_value(0.0), run_time=0.45 * t)
            self.play(p.animate.set_value(0.9), run_time=max(0.5, 0.5 * t - 0.3))

        lo = 1.75
        seen = ValueTracker(-lo)

        def curve():
            xs = np.linspace(-lo, max(seen.get_value(), -lo + 0.01), 120)
            out = VMobject(stroke_color=YELLOW, stroke_width=7)
            return out.set_points_as_corners([[SX * a, ZERO + RY * float(reward(a)), 0] for a in xs])

        zero = DashedLine([-6.6, ZERO, 0], [6.6, ZERO, 0], color=DIM, stroke_width=2)
        zero_name = T("score 0", 30, DIM).next_to(zero, UP, buff=0.1).align_to(zero, LEFT)
        with self.beat("trace") as t:
            self.play(FadeOut(names), FadeIn(zero, zero_name), p.animate.set_value(-lo), run_time=0.22 * t)
            drawn = always_redraw(curve)
            head = always_redraw(lambda: Dot([SX * p.get_value(), ZERO + RY * float(reward(p.get_value())), 0],
                                             radius=0.13, color=YELLOW))
            seen.add_updater(lambda m: m.set_value(p.get_value()))
            self.add(seen, drawn, head)
            self.play(p.animate.set_value(lo), run_time=0.72 * t, rate_func=linear)
            seen.clear_updaters()

        with self.beat("formula") as t:
            still = curve()
            drawn.clear_updaters()
            self.play(FadeOut(stick, head, zero_name, zero), *dim(real, model, to=0.45), run_time=0.4)
            eq = paint(M('{{ "reward" : r }} = log frac({{ "real" : q }}, {{ "model" : p }})', 54), r=YELLOW, q=BLUE, p=ORANGE)
            eq.move_to([-6.7, 3.05, 0], aligned_edge=LEFT)
            self.play(Write(eq), run_time=0.25 * t)
            good, bad = Dot([0, ZERO + RY * float(reward(0)), 0], radius=0.15, color=GREEN), Dot(
                [SX * 1.5, ZERO + RY * float(reward(1.5)), 0], radius=0.15, color=RED)
            self.play(FadeIn(good, scale=3), Flash(good, color=GREEN), run_time=0.12 * t)
            self.play(MoveAlongPath(good, Line(good.get_center(), good.get_center())), FadeIn(bad, scale=3),
                      Flash(bad, color=RED), run_time=0.14 * t)
            self.play(Indicate(eq, color=None, scale_factor=1.08), run_time=0.2 * t)
        self.clear_all()
