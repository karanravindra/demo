from video.shared import *

SECOND = 1.1 * (toy.C - 3.2) ** 2 / 3.17        # a slope down to the right, written as bump heights


class Chapter(Narrated):
    def construct(self):
        w = World([MANY[-1], MANY[-1] + SECOND], 60, k=40)
        self.add(w.land, w.marbles, w.note)
        lift = 0.6
        ys = heights(SECOND, GX) + lift
        slope = VMobject(stroke_color=PURPLE, stroke_width=6).set_points_as_corners(np.column_stack([GX * SX, ys, 0 * GX]))
        with self.beat("add"):
            self.until("second")
            self.play(Create(slope), run_time=1.0)
            plus = T("+", 80, PURPLE).move_to([0.2, 2.6, 0])
            self.until("add")
            self.play(FadeIn(plus, scale=0.5), run_time=0.35)
            self.play(FadeOut(plus, run_time=0.3), slope.animate.shift(DOWN * 1.2).set_stroke(opacity=0),
                      glide(w.m, 1, 1.0), glide(w.k, 0, 1.0))

        with self.beat("both"):
            self.play(glide(w.k, 30, 2.4, linear))
            self.until("stack")
            self.play(glide(w.k, 60, 1.6, linear))

        bars = Bars([0, 0, 0], None, ORANGE, unit=4.6, width=1.5, gap=1.9).place(0, -1.7)
        blocks = VGroup()
        for n, b in enumerate(bars.bars, 1):
            row = VGroup(*[RoundedRectangle(width=0.5, height=0.5, corner_radius=0.08, stroke_width=0, fill_color=PURPLE, fill_opacity=1)
                           for _ in range(n)]).arrange(RIGHT, buff=0.14)
            blocks.add(row.move_to([b.get_x(), -2.25, 0]))
        src = T("CLEVR scenes, accuracy, from the project page", 28, DIM).move_to([0, -3.4, 0])
        with self.beat("clevr"):
            self.clear_all(run_time=0.4)
            self.play(FadeIn(bars, src), run_time=0.4)
            shown = [0, 0, 0]
            for i, (cue, v, text, say) in enumerate((("one object", 0.982, "98.2%", "98"), ("two", 0.788, "78.8%", "79"),
                                                     ("three", 0.495, "49.5%", "half"))):
                self.until(cue)
                self.play(FadeIn(blocks[i], shift=DOWN * 0.3), run_time=0.4)
                self.until(say)
                shown[i] = v
                self.play(*bars.to(shown), run_time=0.5)
                self.play(FadeIn(T(text, 44).move_to([bars.bars[i].get_x(), -1.7 + 4.6 * v + 0.4, 0])), run_time=0.3)

        with self.beat("price"):
            self.clear_all(run_time=0.4)
            ticks = VGroup(*[Rectangle(width=0.12, height=0.9, stroke_width=0, fill_color=ORANGE, fill_opacity=1)
                             .move_to([-6.0 + i * 0.19, 1.2, 0]) for i in range(64)])
            one = ticks[0].copy().set_fill(DIM).move_to([-6.0, -1.2, 0])
            labels = VGroup(T("Attractor Modeling: 64 steps", 40, ORANGE).move_to([-6.06, 2.2, 0], aligned_edge=LEFT),
                            T("one-step generator: 1 step", 40).move_to([-6.06, -0.2, 0], aligned_edge=LEFT))
            self.until("64")
            self.play(FadeIn(labels[0]), run_time=0.3)
            self.play(LaggedStart(*[FadeIn(t, shift=DOWN * 0.3) for t in ticks], lag_ratio=0.1), run_time=1.6)
            self.until("one-step")
            self.play(FadeIn(labels[1]), run_time=0.4)
            self.until("exactly one")
            self.play(FadeIn(one, shift=DOWN * 0.5), run_time=0.4)

        w = World([MANY[-1]], 220)
        with self.beat("end") as t:
            self.play(*[FadeOut(m) for m in self.mobjects], run_time=0.35)
            self.play(FadeIn(*w.ground(), *w.plot()), run_time=0.5)
            self.until("don't need")
            self.play(glide(w.k, 30, 2.0, linear))
            self.until("ground does")
            self.play(w.land.animate(rate_func=there_and_back).set_stroke(width=12), glide(w.k, 60, 0.9, linear))
            self.play(glide(w.k, 130, 1.8, linear))
        self.clear_all(run_time=0.6)
