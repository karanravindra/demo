from kit.stage import *
from video.shared import *


class Chapter(Narrated):
    def construct(self):
        x = ValueTracker(0)
        big = always_redraw(lambda: cat(x.get_value(), 1.95).shift(UP * 0.5))
        slider = Slider(x, -1.6, 1.6, '"lopsidedness"', color=FG, width=5.0, digits=1).move_to([0, -2.9, 0])

        with self.beat("cat") as t:
            self.add(big)
            self.play(FadeIn(slider, shift=UP * 0.3), run_time=0.6)
            self.wait(0.12 * t)
            self.play(x.animate.set_value(1.35), run_time=0.27 * t)
            self.play(x.animate.set_value(-1.35), run_time=0.3 * t)
            self.play(x.animate.set_value(0), run_time=max(0.3, 0.31 * t - 0.6))

        line, real, tag = axis(), hill(TAU, BLUE), toy_tag()
        blue_name = T("real photos", 38, BLUE).move_to([2.6, 0.7, 0])
        draws = np.random.default_rng(3).normal(0, TAU, 70)
        ticks = VGroup(*[Line(UP * 0.17, DOWN * 0.17, color=BLUE, stroke_width=3).move_to([SX * d, -1.35, 0])
                         for d in draws])
        with self.beat("data") as t:
            big.clear_updaters()
            slider.clear_updaters()
            self.play(FadeOut(slider), big.animate.scale(0.62 / 1.95).move_to([0, -2.75, 0]), FadeIn(line, tag),
                      run_time=0.7)
            self.play(LaggedStart(*[FadeIn(k, shift=DOWN * 2.5) for k in ticks], lag_ratio=0.03), run_time=0.5 * t)
            flat = hill(TAU, BLUE, sy=0.01)
            self.play(ReplacementTransform(flat, real), FadeIn(blue_name), run_time=max(0.5, 0.45 * t - 0.8))

        s = ValueTracker(TAU)
        spread = s.get_value
        model, cats = live_hill(spread, ORANGE), live_cats(spread)
        orange_name = T("the model's pictures", 38, ORANGE).move_to([4.3, -0.45, 0])
        with self.beat("model") as t:
            self.play(FadeOut(ticks, big), run_time=0.35)
            self.play(FadeIn(model, cats), run_time=0.15 * t)
            self.play(s.animate.set_value(WIDE), FadeIn(orange_name), run_time=0.6 * t)

        with self.beat("puzzle") as t:
            tails = VGroup()
            for sign in (-1, 1):
                xs = np.linspace(0.75, 2.3, 60) * sign
                pts = [[SX * a, -1.35 + SY * h, 0] for a, h in zip(xs, pdf(xs, WIDE))]
                tail = VMobject(stroke_width=0, fill_color=RED, fill_opacity=0.75)
                tail.set_points_as_corners([*pts, [pts[-1][0], -1.35, 0], [pts[0][0], -1.35, 0], pts[0]])
                tails.add(tail)
            crooked = [cats[i] for i in (1, 3)]
            marks = VGroup(*[SurroundingRectangle(c, color=RED, buff=0.08, corner_radius=0.12) for c in crooked])
            self.play(FadeOut(orange_name), FadeIn(tails), run_time=0.3 * t)
            self.play(Create(marks), run_time=0.3 * t)
            self.play(tails.animate(rate_func=there_and_back).set_fill(opacity=0.3), run_time=0.4 * t + 0.4)

        with self.beat("promise") as t:
            raters = card("people's scores", YELLOW, size=40).move_to([4.4, 1.6, 0])
            self.play(FadeOut(tails, marks), FadeIn(raters, shift=DOWN * 0.4), run_time=0.17 * t)
            self.wait(0.13 * t)
            cross = Line(raters.get_corner(DL), raters.get_corner(UR), color=RED, stroke_width=6)
            self.play(Create(cross), run_time=0.12 * t)
            self.play(FadeOut(raters, cross, shift=RIGHT), run_time=0.13 * t)
            glow = hill(TAU, YELLOW, fill=0.55)
            self.play(FadeIn(glow), run_time=0.15 * t)
            self.play(glow.animate(rate_func=there_and_back).scale(1.08, about_edge=DOWN), run_time=0.25 * t)
        self.clear_all()
