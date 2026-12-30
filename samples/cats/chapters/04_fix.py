from samples.cats.shared import *


class Chapter(Narrated):
    def construct(self):
        real, model = herd("real", REAL_BAD, SMALL, True), herd("model", MODEL_BAD, SMALL, True)
        heads, judge = small_heads(), judge_box()
        even, crooked = scales("even"), scales("crooked")
        rows, faces = VGroup(odds("even"), odds("crooked")), VGroup(even[0], crooked[0])
        evidence = VGroup(judge, even[1:], crooked[1:])
        self.add(real, model, heads, rows, evidence, faces, toy())

        with self.beat("times"):
            self.until("model's cats")
            self.play(Indicate(heads[1], scale_factor=1.15, color=ORANGE), run_time=0.5)
            self.until("multiply")
            sums, marks = [], []
            for y, n, k in ((0.75, "60", "1.5"), (-1.45, "40", "0.25")):
                s = VGroup(T(n, 52, ORANGE), T("×", 52, DIM), T(k, 52, GREEN), T("\\=", 52, DIM), T("?", 60, FG))
                s.arrange(RIGHT, buff=0.22).move_to([-1.55, y, 0], aligned_edge=LEFT)
                sums.append(s)
            self.play(FadeOut(rows), FadeOut(evidence), faces[0].animate.set_y(0.75), faces[1].animate.set_y(-1.45),
                      run_time=0.4)
            self.play(*[FadeIn(s[:4], shift=LEFT * 0.3) for s in sums], run_time=0.5)
            self.until("what do you")
            self.play(LaggedStart(*[GrowFromCenter(s[4]) for s in sums], lag_ratio=0.4), run_time=0.7)

        bad = sorted(MODEL_BAD)
        with self.beat("multiply"):
            for cue, s, value in (("ninety", sums[0], "90"), ("ten", sums[1], "10")):
                self.until(cue)
                new = T(value, 60, ORANGE).move_to(s[4], aligned_edge=LEFT)
                self.play(FadeOut(s[4]), run_time=0.15)
                self.play(FadeIn(new, scale=0.5), run_time=0.35)
                if value == "90":  # three rows stand up, one stays
                    self.play(LaggedStart(*[Transform(model[i], icon(ORANGE, 0, SMALL).move_to(model[i]))
                                            for i in bad[:30]], lag_ratio=0.06), run_time=1.1)
                else:
                    self.play(hop([model[i] for i in bad[30:]], 0.12), run_time=0.7)
                s[4].become(new)

        with self.beat("match"):
            self.until("exactly")
            fixed = VGroup(*[cat(i, "model", set(bad[30:]), BIG, k) for i, k in enumerate(cell_of("model"))])
            for s in sums:
                self.remove(s)
            stuff = [m for m in self.mobjects if m.get_center()[0] ** 2 < 9 and m is not self.camera.frame]
            self.play(*[FadeOut(m) for m in stuff], run_time=0.25)
            self.play(Transform(real, herd("real", REAL_BAD, BIG, True)), Transform(model, fixed),
                      heads[0].animate.become(title("real")), heads[1].animate.become(title("model")), run_time=0.8)
            self.until("real photos")
            self.play(*[LaggedStart(*[c.animate(rate_func=there_and_back).shift(UP * 0.12)
                                      for c in sorted(cats, key=lambda c: -c.get_y())], lag_ratio=0.02)
                        for cats in (real, model)], run_time=1.1)
            self.until("nobody")
            self.play(*[FadeIn(Count(ValueTracker(10), s), shift=DOWN * 0.2) for s in ("real", "model")], run_time=0.4)

        with self.beat("log"):
            eq = M("{{ \"reward\" : r }} thin = log({{ \"real\" : a }} \\/ {{ \"model\" : b }})", 56)
            paint(eq, r=GREEN, a=BLUE, b=ORANGE)
            eq.move_to([0, -3.55, 0])
            self.until("log")
            self.play(Write(eq), run_time=0.9)
            self.until("reward")
            self.play(Indicate(eq.select("r"), scale_factor=1.15, color=GREEN), run_time=0.5)
            self.until("all along")
            self.play(hop(real[::5]), run_time=0.8)
