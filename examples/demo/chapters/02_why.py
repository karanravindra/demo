from kit.stage import *


class Chapter(Narrated):
    def construct(self):
        eq = M('p_i = ({{ exp : e }}(s_i \\/ {{ T : t }})) / (sum_j {{ exp : e_2 }}(s_j \\/ {{ T : t_2 }}))', 54)
        paint(eq, t=PURPLE, t_2=PURPLE)
        with self.beat("formula"):
            self.play(Write(eq), run_time=1.2)
            self.until("divided by T")
            self.play(*[Indicate(eq.select(x), scale_factor=1.2, color=PURPLE) for x in ("t", "t_2")], run_time=0.6)
            self.until("exponential")
            self.play(*[eq.select(x).animate.set_color(YELLOW) for x in ("e", "e_2")], run_time=0.5)

        temp, gap = ValueTracker(2.0), ValueTracker(0.5)
        gap.add_updater(lambda g: g.set_value(1 / temp.get_value()))
        curve = Curve(lambda x: 1 / (1 + np.exp(-x)), [-6, 6, 2], [0, 1, 0.5], gap, width=8,
                      x_label="score gap, after dividing by T", y_label="chance the leader wins").shift(DOWN * 0.3)
        slider = Slider(temp, 0.18, 2, "T").to_edge(DOWN, buff=0.35)
        self.play(eq.animate.scale(0.7).to_edge(UP, buff=0.4), FadeIn(curve), FadeIn(slider), run_time=0.6)
        with self.beat("gap"):
            self.add(gap)
            self.until("shrinking")
            self.play(temp.animate.set_value(0.5), run_time=1.0)
            self.until("stretches")
            self.play(temp.animate.set_value(0.2), run_time=1.2)
            self.until("runs away")
            self.play(Flash(curve.dot, color=YELLOW), run_time=0.6)
        self.clear_all(run_time=0.4)
