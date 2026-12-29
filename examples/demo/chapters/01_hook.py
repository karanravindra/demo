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

        with self.beat("scores") as t:
            self.play(FadeIn(prompt, shift=RIGHT * 0.4), run_time=0.5)
            self.play(FadeIn(bars), flow(prompt, bars, count=10, run_time=0.35 * t))
            self.play(*bars.to(softmax(1.0)), run_time=0.35 * t)

        bars.follow(lambda: softmax(temperature.get_value()))
        with self.beat("knob") as t:
            self.play(FadeIn(slider, shift=UP * 0.3), run_time=0.5)
            self.play(temperature.animate.set_value(1.6), run_time=0.35 * t)
            self.play(temperature.animate.set_value(1.0), run_time=0.35 * t)

        with self.beat("guess") as t:
            self.focus(bars, zoom_out=1.25, run_time=0.8)
            self.play(temperature.animate(rate_func=wiggle).set_value(1.3), run_time=0.5 * t)
            self.unfocus()

        with self.beat("cold") as t:
            self.play(temperature.animate.set_value(0.12), run_time=0.45 * t)
            self.play(temperature.animate.set_value(2.8), run_time=0.45 * t)
        self.clear_all()
