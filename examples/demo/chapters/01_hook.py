from kit.stage import *

SCORES = np.array([2.0, 1.2, 0.4, -0.5])
WORDS = ["mat", "sofa", "roof", "moon"]


def softmax(t):
    p = np.exp(SCORES / t - max(SCORES / t))
    return p / p.sum()


class Chapter(Narrated):
    def construct(self):
        prompt = card("The cat sat on the ...", BLUE).move_to([-4.3, 1.2, 0])
        temperature = ValueTracker(1.0)
        bars = Bars([0.02] * 4, WORDS, YELLOW, unit=4.0, width=1.1, gap=0.4).move_to([2.8, -1.1, 0])
        slider = Slider(temperature, 0.05, 3, "T").to_edge(DOWN, buff=0.4)

        with self.beat("scores"):
            self.play(FadeIn(prompt, shift=RIGHT * 0.4), FadeIn(bars), run_time=0.5)
            self.until("every possible")
            self.play(flow(prompt, bars, count=6, run_time=0.9))
            self.until("score")
            self.play(LaggedStart(*bars.to(softmax(1.0)), lag_ratio=0.3), run_time=0.9)
            self.until("choice")
            ring = SurroundingRectangle(VGroup(bars.bars[0], bars.names[0]), color=GREEN, buff=0.12)
            self.play(Create(ring), run_time=0.5)
            self.until("turn one")
            self.play(FadeOut(ring), run_time=0.4)

        bars.follow(lambda: softmax(temperature.get_value()))
        with self.beat("knob"):
            self.until("knob")
            self.play(FadeIn(slider, shift=UP * 0.3), run_time=0.5)
            self.until("temperature")
            self.play(Indicate(slider[3], scale_factor=1.2, color=PURPLE), run_time=0.5)
            self.until("turning it up")
            self.play(temperature.animate.set_value(2.0), run_time=1.2)

        with self.beat("guess"):
            self.play(temperature.animate.set_value(1.0), run_time=0.7)
            self.until("four bars")
            self.play(LaggedStart(*[Indicate(n, scale_factor=1.2, color=YELLOW) for n in bars.names], lag_ratio=0.3),
                      run_time=1.0)
            self.until("zero")
            self.play(temperature.animate(rate_func=wiggle).set_value(1.3), run_time=0.8)

        with self.beat("cold"):
            self.until("collapses")
            self.play(temperature.animate.set_value(0.12), run_time=1.0)
            self.until("back up")
            self.play(temperature.animate.set_value(2.8), run_time=1.4)
        self.clear_all(run_time=0.4)
