from kit.stage import *
from video.shared import *


class Chapter(Narrated):
    def construct(self):
        lam = ValueTracker(0)
        spread = lambda: tilted(lam.get_value())
        line, real = axis(), hill(TAU, BLUE)
        model, cats, tag = live_hill(spread, ORANGE), live_cats(spread), toy_tag()
        blue_name = T("real photos", 38, BLUE).move_to([2.5, 0.7, 0])

        with self.beat("back") as t:
            row = cat_row(WIDE)
            self.play(FadeIn(line, model, tag), LaggedStart(*[FadeIn(c, shift=UP * 0.3) for c in row],
                                                            lag_ratio=0.15), run_time=0.45 * t)
            self.remove(row, *row)
            self.add(cats)
            flat = hill(TAU, BLUE, sy=0.01)
            self.play(ReplacementTransform(flat, real), FadeIn(blue_name), run_time=0.35 * t)

        lo, p = 1.55, ValueTracker(-1.55)
        height = lambda a: 1.55 + 0.27 * float(reward(a))

        def curve():
            xs = np.linspace(-lo, max(p.get_value(), -lo + 0.01), 110)
            glow = VMobject(stroke_color=YELLOW, stroke_width=7)
            glow.set_points_as_corners([[SX * a, height(a), 0] for a in xs])
            at = xs[-1]
            return VGroup(glow, Dot([SX * at, height(at), 0], radius=0.13, color=YELLOW),
                          Line([SX * at, -1.35, 0], [SX * at, height(at), 0], color=FG, stroke_width=2))

        with self.beat("compare") as t:
            sweep = always_redraw(curve)
            self.play(FadeOut(blue_name), FadeIn(sweep), run_time=0.12 * t)
            self.play(p.animate.set_value(lo), run_time=0.75 * t, rate_func=linear)
            sweep.clear_updaters()

        with self.beat("end") as t:
            slider = Slider(lam, 0, 1, "lambda", width=3.0).move_to([-4.3, 3.2, 0])
            self.play(FadeOut(sweep[2], sweep[1]), FadeIn(slider), run_time=0.12 * t)
            self.play(lam.animate.set_value(1), run_time=0.42 * t)
            for c in (cats, model):
                c.clear_updaters()
            self.play(FadeOut(slider, sweep[0]), FadeOut(cats), FadeIn(cat_row(TAU, color=GREEN)), run_time=0.12 * t)
            glow = hill(TAU, YELLOW, fill=0.5)
            self.play(FadeIn(glow), run_time=0.12 * t)
            self.play(glow.animate(rate_func=there_and_back).scale(1.08, about_edge=DOWN), run_time=0.16 * t)
            cite = T("Beltran-Velez et al., 2026. arXiv 2606.19162", 32, DIM).to_corner(UL, buff=0.4)
            self.play(FadeIn(cite), run_time=0.4)
        self.wait(1.2)
        self.clear_all(1.0)
