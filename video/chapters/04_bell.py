from video.shared import *


class Chapter(Narrated):
    def construct(self):
        w = World([ONE[-1], MANY[-1]], 160)
        self.add(*w.all())

        with self.beat("done"):
            self.until("stop the marbles")
            self.play(glide(w.k, 8, 1.3, linear))
            self.until("nearly perfect")
            self.play(w.blue.animate(rate_func=there_and_back).set_fill(BLUE, 0.9), run_time=0.7)
            self.until("are we done")
            self.play(Indicate(w.steps[0], scale_factor=1.2, color=YELLOW), run_time=0.6)

        with self.beat("slide"):
            self.until("rolling")
            self.play(glide(w.k, 32, 3.4, linear))
            self.until("bunched")
            self.play(w.pile.animate(rate_func=there_and_back).set_stroke(width=11), run_time=0.6)
            self.until("mismatch")
            self.play(w.meter[1].animate(rate_func=there_and_back).set_fill(YELLOW), run_time=0.5)
            self.until("fivefold")
            self.play(w.meter[0].animate(rate_func=there_and_back).scale(1.15), run_time=0.6)

        with self.beat("why"):
            self.until("Nobody")
            self.play(glide(w.k, 8, 1.2))
            x = w.px[0][8]
            slope = -(toy.dphi(x) @ ONE[-1] + 0.04 * x)
            ids = [i for i in np.argsort(x) if x[i] < 0 and abs(slope[i]) > 0.8][1::4]
            arrows = VGroup(*[Arrow(p + UP * 0.35, p + UP * 0.35 + RIGHT * np.clip(slope[i] * 0.45, -1.3, 1.3), buff=0,
                                    color=YELLOW, stroke_width=6, tip_length=0.2, max_tip_length_to_length_ratio=0.5)
                              for i, p in ((i, w.spot(x)[i]) for i in ids)])
            self.until("after step eight")
            self.play(Indicate(w.steps[0], scale_factor=1.2, color=YELLOW), run_time=0.6)
            self.until("passing through")
            self.play(LaggedStart(*[GrowArrow(a) for a in arrows], lag_ratio=0.15), run_time=0.8)
            self.until("still moving")
            self.play(FadeOut(arrows), glide(w.k, 14, 1.0))

        horizons = np.array([8, 16, 32, 64, 96])
        flags = Bars(list(8 / horizons), [str(h) for h in horizons], YELLOW, unit=1.9, width=1.0, gap=0.7).place(0, 0.95)
        label = T("how often each stop is used in training", 34, DIM).move_to([0.9, 3.4, 0])
        with self.beat("bell"):
            self.play(FadeOut(*w.plot(), w.meter, w.steps), run_time=0.4)
            self.until("random")
            self.play(FadeIn(label), LaggedStart(*[FadeIn(VGroup(b, n), shift=UP * 0.3) for b, n in zip(flags.bars, flags.names)],
                                                 lag_ratio=0.2), run_time=0.9)
            self.until("eight")
            self.play(Indicate(flags.names[0], scale_factor=1.2, color=YELLOW), run_time=0.5)
            self.until("ninety-six")
            self.play(Indicate(flags.names[4], scale_factor=1.2, color=YELLOW), run_time=0.5)
            self.until("more often")
            self.play(flags.bars[0].animate(rate_func=there_and_back).set_fill(ORANGE), run_time=0.6)

        with self.beat("walls"):
            self.until("steep")
            steep = Arrow([2.35, 0.2, 0], [3.0, -1.2, 0], color=YELLOW, buff=0, stroke_width=8)
            self.play(GrowArrow(steep), run_time=0.5)
            self.until("Long rolls")
            self.play(FadeOut(steep), run_time=0.3)
            self.play(glide(w.m, 1, 1.5))
            wall = Arrow([-5.9, -2.0, 0], [-5.9, -0.3, 0], color=YELLOW, buff=0, stroke_width=8)
            self.until("so they don't")
            self.play(GrowArrow(wall), run_time=0.5)

        with self.beat("again"):
            self.play(FadeOut(flags, label, wall), run_time=0.35)
            self.play(FadeIn(*w.plot()), glide(w.k, 0, 0.6), run_time=0.6)
            self.add(w.meter, w.steps)
            self.until("same marbles")
            self.play(glide(w.k, 8, 1.4, linear))
            self.until("thirty-two")
            self.play(glide(w.k, 40, 1.2, linear))
            self.until("ninety-six")
            self.play(glide(w.k, 104, 1.2, linear))
            self.until("holds")
            self.play(glide(w.k, 135, 0.7, linear))

        with self.beat("name"):
            self.play(FadeOut(w.meter, w.steps), run_time=0.35)
            title = name_tag("Attractor Modeling", GREEN, (0, 3.35, 0), 56)
            self.until("attractor")
            self.play(w.land.animate(rate_func=there_and_back).set_stroke(width=12), run_time=0.7)
            self.until("fall into")
            self.play(glide(w.k, 160, 1.4, linear))
            self.until("attractor modeling")
            self.play(Write(title), run_time=0.8)
        self.clear_all(run_time=0.4)
