from samples.cats.shared import *


class Chapter(Narrated):
    def construct(self):
        real, model = herd("real", REAL_BAD), herd("model", MODEL_BAD)
        n, m = ValueTracker(10), ValueTracker(40)
        count = Count(m, "model")
        self.add(real, model, title("real"), title("model"), Count(n, "real"), count, toy())
        bad = sorted(MODEL_BAD, key=lambda i: (i * 37) % 101)

        with self.beat("reward"):
            self.until("reward")
            rule = T("+1 for every even cat", 40, GREEN).move_to([0, -3.6, 0])
            self.play(FadeIn(rule, shift=UP * 0.3), run_time=0.5)
            self.until("looks right")
            self.play(hop([model[i] for i in range(100) if i not in MODEL_BAD][::3]), run_time=0.9)
            self.until("sure enough")
            self.play(LaggedStart(*turn(model, bad[:18], "model", set()), lag_ratio=0.25),
                      m.animate(rate_func=linear).set_value(22), run_time=2.0)

        with self.beat("overshoot") as t:
            self.play(LaggedStart(*turn(model, bad[18:26], "model", set()), lag_ratio=0.3),
                      m.animate(rate_func=linear).set_value(14), run_time=1.6)
            self.until("straight past")
            self.play(LaggedStart(*turn(model, bad[26:], "model", set()), lag_ratio=0.3),
                      m.animate(rate_func=linear).set_value(0), run_time=2.0)
            self.until("now it can't")
            box = SurroundingRectangle(count, color=RED, buff=0.14)
            self.play(Create(box), run_time=0.5)
            self.until("crooked cat")
            self.play(hop(model[::7]), run_time=0.8)

        with self.beat("rewind"):
            self.until("rewind")
            self.play(FadeOut(box), FadeOut(rule), run_time=0.3)
            self.play(LaggedStart(*turn(model, bad[::-1], "model", MODEL_BAD), lag_ratio=0.04),
                      m.animate(rate_func=linear).set_value(40), run_time=0.9)
            self.until("the ten")
            self.play(hop([real[i] for i in sorted(REAL_BAD)], 0.22), run_time=0.9)
