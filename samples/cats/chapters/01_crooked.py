from samples.cats.shared import *


class Chapter(Narrated):
    def construct(self):
        real = herd("real", set())
        with self.beat("real"):
            self.play(FadeIn(title("real"), shift=DOWN * 0.2),
                      LaggedStart(*[GrowFromCenter(c) for c in real], lag_ratio=0.03), run_time=1.5)
            self.add(toy())
            self.until("ten")
            n = ValueTracker(0)
            self.add(Count(n, "real"))
            self.play(LaggedStart(*turn(real, sorted(REAL_BAD), "real", REAL_BAD), lag_ratio=0.15),
                      n.animate(rate_func=linear).set_value(10), run_time=1.0)

        with self.beat("model"):
            self.until("train")
            self.play(FadeIn(title("model"), shift=DOWN * 0.2), run_time=0.4)
            self.until("these photos")
            self.play(hop(real[::9]), run_time=0.8)
            self.until("a hundred")
            model = herd("model", set())
            self.play(LaggedStart(*[FadeIn(c, shift=RIGHT * 1.2, scale=0.4) for c in model], lag_ratio=0.03),
                      run_time=1.3)
            self.until("forty")
            m = ValueTracker(0)
            self.add(Count(m, "model"))
            self.play(LaggedStart(*turn(model, sorted(MODEL_BAD), "model", MODEL_BAD), lag_ratio=0.08),
                      m.animate(rate_func=linear).set_value(40), run_time=1.3)

        with self.beat("ask"):
            self.until("ten")
            self.play(hop([real[i] for i in sorted(REAL_BAD)]), run_time=0.9)
            self.until("back to ten")
            self.play(hop([model[i] for i in sorted(MODEL_BAD)]), run_time=1.1)
