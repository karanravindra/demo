from kit.stage import *
from video.shared import *


class Chapter(Narrated):
    def construct(self):
        lam = ValueTracker(0)
        spread = lambda: tilted(lam.get_value())
        real, line, tag = hill(TAU, BLUE), axis(), toy_tag()
        model = live_hill(spread, ORANGE)
        cats = live_cats(spread)
        slider = Slider(lam, 0, 4, "lambda", width=3.0).move_to([-4.3, 2.9, 0])
        tick = Line(UP * 0.16, DOWN * 0.16, color=FG, stroke_width=4).move_to(
            slider[0].point_from_proportion(1 / 4))
        one = T("1", 32).next_to(tick, DOWN, buff=0.12)
        blue_name = T("real", 36, BLUE).move_to([1.45, 0.75, 0])
        orange_name = T("model", 36, ORANGE).move_to([3.0, -0.55, 0])

        with self.beat("tilt") as t:
            self.play(FadeIn(line, real, model, tag, blue_name, orange_name), FadeIn(cats), run_time=0.8)
            self.play(FadeIn(slider, shift=DOWN * 0.3), run_time=0.6)
            self.play(lam.animate.set_value(0.35), run_time=0.4 * t)
            self.play(lam.animate.set_value(0.12), run_time=max(0.3, 0.6 * t - 1.6))

        with self.beat("guess") as t:
            self.play(FadeIn(tick, one), Flash(tick, color=FG), run_time=0.8)
            self.play(lam.animate(rate_func=lambda a: np.sin(3 * PI * a) ** 2).set_value(0.35), run_time=t)

        with self.beat("land") as t:
            self.play(FadeOut(orange_name), run_time=0.3)
            self.play(lam.animate.set_value(1), run_time=0.5 * t)
            exact = T("model = real", 40, GREEN).move_to([3.6, 1.0, 0])
            self.play(FadeOut(blue_name), FadeIn(exact, shift=UP * 0.2),
                      Circumscribe(real, color=GREEN, buff=0.1), run_time=0.35 * t)

        with self.beat("cancel") as t:
            stage = Group(line, real, model, cats, slider, tick, one, exact, tag)
            for m in (model, cats, slider):
                m.suspend_updating()
            stage.save_state()
            self.play(FadeOut(stage), run_time=0.4)
            eq = M('{{ p_"new" : n }} = {{ p_"old" : a }} times frac({{ q_"real" : q }}, {{ p_"old" : b }})', 96)
            paint(eq, n=GREEN, a=ORANGE, q=BLUE, b=ORANGE)
            note = M('lambda = 1', 48, PURPLE).move_to([0, 2.4, 0])
            self.play(Write(eq), FadeIn(note), run_time=0.36 * t)
            a, b = eq.select("a"), eq.select("b")
            self.play(Indicate(a, color=ORANGE, scale_factor=1.15), Indicate(b, color=ORANGE, scale_factor=1.15),
                      run_time=0.14 * t)
            cuts = VGroup(*[Line(m.get_corner(DL) + 0.1 * DL, m.get_corner(UR) + 0.1 * UR, color=RED, stroke_width=7)
                            for m in (a, b)])
            self.play(Create(cuts), run_time=0.14 * t)
            result = M('{{ p_"new" : n }} = {{ q_"real" : q }}', 96)
            paint(result, n=GREEN, q=BLUE)
            self.play(FadeOut(cuts, a, b), run_time=0.3)
            self.play(FadeOut(eq), run_time=0.25)
            self.play(FadeIn(result, scale=1.15), run_time=0.5)

        with self.beat("over") as t:
            self.play(FadeOut(result, note), run_time=0.3)
            self.remove(exact)
            stage.remove(exact)
            fresh_model, fresh_cats = live_hill(spread, ORANGE), live_cats(spread)
            slider = Slider(lam, 0, 4, "lambda", width=3.0).move_to([-4.3, 2.9, 0])
            tick = Line(UP * 0.16, DOWN * 0.16, color=FG, stroke_width=4).move_to(
                slider[0].point_from_proportion(1 / 4))
            one = T("1", 32).next_to(tick, DOWN, buff=0.12)
            real, line, tag = hill(TAU, BLUE), axis(), toy_tag()
            self.play(FadeIn(line, real, fresh_model, fresh_cats, slider, tick, one, tag), run_time=0.5)
            self.play(lam.animate.set_value(4), run_time=0.6 * t)
            less = T("less variety than real", 38, RED).move_to([4.2, 1.2, 0])
            self.play(FadeIn(less, shift=LEFT * 0.2), run_time=0.5)

        with self.beat("practice") as t:
            self.clear_all(0.4)
            title = T("dial settings tested in the paper", 40, DIM).move_to([0, 2.8, 0])
            xs = [-5, -2.5, 0, 2.5, 5]
            track = Line([-6, 0, 0], [6, 0, 0], color=DIM, stroke_width=5)
            dots = VGroup(*[Dot([x, 0, 0], radius=0.14, color=DIM) for x in xs])
            nums = VGroup(*[T(n, 60).move_to([x, -0.85, 0]) for n, x in zip(("1", "5", "10", "20", "40"), xs)])
            knob = Dot([xs[0], 0, 0], radius=0.28, color=PURPLE)
            sym = M("lambda", 60, PURPLE).add_updater(lambda m: m.next_to(knob, UP, buff=0.25))
            self.play(FadeIn(title, track, dots, nums, knob, sym), run_time=0.5)
            zone = RoundedRectangle(width=4.1, height=2.9, corner_radius=0.25, color=GREEN, stroke_width=4,
                                    fill_opacity=0.12).move_to([-1.25, -0.05, 0])
            best = T("closest to real data", 38, GREEN).next_to(zone, DOWN, buff=0.3)
            self.play(knob.animate.move_to([xs[1], 0, 0]), run_time=0.22 * t)
            self.play(Create(zone), FadeIn(best), knob.animate.move_to([xs[2], 0, 0]), run_time=0.24 * t)
            bad = T("variety drops", 38, RED).move_to([3.75, best.get_y(), 0])
            self.play(knob.animate.move_to([xs[3], 0, 0]).set_color(RED), nums[3].animate.set_color(RED),
                      FadeIn(bad), run_time=0.2 * t)
            self.play(knob.animate.move_to([xs[4], 0, 0]), nums[4].animate.set_color(RED), run_time=0.14 * t)
            sym.clear_updaters()
        self.clear_all()
