from kit.stage import *


class Chapter(Narrated):
    def construct(self):
        eq = M('p_i = exp(s_i \\/ {{ T : t }}) / (sum_j exp(s_j \\/ {{ T : t_2 }}))', 54)
        paint(eq, t=PURPLE, t_2=PURPLE)
        with self.beat("formula") as t:
            self.play(Write(eq), run_time=0.5 * t)
            self.play(Indicate(eq.select("t"), scale_factor=1.2, color=PURPLE),
                      Indicate(eq.select("t_2"), scale_factor=1.2, color=PURPLE), run_time=0.3 * t)

        self.play(eq.animate.scale(0.7).to_edge(UP, buff=0.4), run_time=0.5)
        temp, gap = ValueTracker(2.0), ValueTracker(0.5)
        gap.add_updater(lambda g: g.set_value(1 / temp.get_value()))
        curve = Curve(lambda x: 1 / (1 + np.exp(-x)), [-6, 6, 2], [0, 1, 0.5], gap, width=8,
                      x_label="score gap, after dividing by T", y_label="chance the leader wins").shift(DOWN * 0.3)
        slider = Slider(temp, 0.18, 2, "T").to_edge(DOWN, buff=0.35)
        with self.beat("gap") as t:
            self.add(gap)
            self.play(FadeIn(curve), FadeIn(slider), run_time=0.5)
            self.play(temp.animate.set_value(0.2), run_time=0.75 * t)
        self.clear_all()
