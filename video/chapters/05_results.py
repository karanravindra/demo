from video.shared import *


def ball(millions, color):
    return Circle(radius=2.05 * np.sqrt(millions / 609), stroke_width=0, fill_color=color, fill_opacity=0.9)


class Chapter(Narrated):
    def construct(self):
        big = ball(609, DIM).move_to([-3, 0.9, 0])
        tiny = ball(8, ORANGE).move_to([3, -0.9, 0])
        names = VGroup(T("TEM: 609 million parameters", 38).move_to([-3, -1.75, 0]), T("AM: 8 million", 38, ORANGE).move_to([3, -1.75, 0]))
        source = T("Table 1, ImageNet 256×256", 28, DIM).to_corner(DR, buff=0.25)
        with self.beat("size"):
            self.until("earlier")
            self.play(GrowFromCenter(big), FadeIn(source), run_time=0.7)
            self.until("609")
            self.play(FadeIn(names[0], shift=UP * 0.2), run_time=0.45)
            self.until("smallest")
            self.play(GrowFromCenter(tiny), run_time=0.5)
            self.until("eight million")
            self.play(FadeIn(names[1], shift=UP * 0.2), run_time=0.45)

        fid = T("FID, lower is better", 34, DIM).move_to([3, 3.3, 0])
        scores = VGroup(T("3.82", 60).move_to([-3, -2.7, 0]), T("3.54", 60, GREEN).move_to([3, -2.7, 0]))
        with self.beat("small"):
            self.until("wins")
            self.play(tiny.animate(rate_func=there_and_back).shift(UP * 1.3), run_time=0.7)
            self.until("three point five")
            self.play(FadeIn(scores[1], scale=0.5), run_time=0.45)
            self.until("three point eight")
            self.play(FadeIn(scores[0], scale=0.5), run_time=0.45)
            self.until("lower")
            self.play(FadeIn(fid, shift=DOWN * 0.3), run_time=0.45)

        am = [3.54, 2.81, 1.76, 1.59]
        sizes = ["8M", "33M", "131M", "460M"]
        unit, base = 1.2, -2.3

        def column(x, v, color, name):
            bar = Rectangle(width=1.1, height=v * unit, stroke_width=0, fill_color=color, fill_opacity=1)
            bar.move_to([x, base + v * unit / 2, 0])
            return VGroup(bar, T(f"{v:.2f}", 36, color if color != DIM else FG).next_to(bar, UP, buff=0.12),
                          T(name, 30, color if color != DIM else FG).move_to([x, base - 0.45, 0]))
        cols = VGroup(*[column(-5.6 + 1.5 * i, v, ORANGE, s) for i, (v, s) in enumerate(zip(am, sizes))])
        dit = column(1.2, 2.27, DIM, "DiT")
        rivals = VGroup(column(3.3, 1.42, DIM, "SiT+REPA"), column(5.5, 1.54, DIM, "Drifting"))
        floor = Line([-6.5, base, 0], [6.5, base, 0], color=DIM, stroke_width=2)
        group = T("Attractor Modeling", 34, ORANGE).move_to([-3.35, base - 1.05, 0])
        with self.beat("scale"):
            self.play(FadeOut(big, names, scores), run_time=0.35)
            self.play(ReplacementTransform(tiny, cols[0][0]), FadeIn(cols[0][1:], floor, group), run_time=0.6)
            self.play(LaggedStart(*[AnimationGroup(GrowFromEdge(c[0], DOWN), FadeIn(c[1:])) for c in cols[1:]], lag_ratio=0.5),
                      run_time=1.6)
            self.until("one point five")
            self.play(Indicate(cols[3][1], scale_factor=1.2, color=GREEN), run_time=0.5)
            self.until("diffusion")
            self.play(GrowFromEdge(dit[0], DOWN), FadeIn(dit[1:]), run_time=0.5)
            self.until("two point two")
            self.play(Indicate(dit[1], scale_factor=1.2, color=YELLOW), run_time=0.5)

        with self.beat("honest"):
            self.until("best")
            self.play(Indicate(cols[3][1], scale_factor=1.2, color=YELLOW), run_time=0.5)
            self.until("flow model")
            self.play(GrowFromEdge(rivals[0][0], DOWN), FadeIn(rivals[0][2]), run_time=0.5)
            self.until("one point four")
            self.play(FadeIn(rivals[0][1], scale=0.5), run_time=0.45)
            self.until("one-step")
            self.play(GrowFromEdge(rivals[1][0], DOWN), FadeIn(rivals[1][2]), run_time=0.5)
            self.until("one point five")
            self.play(FadeIn(rivals[1][1], scale=0.5), run_time=0.45)
            line = DashedLine([-6.5, base + 1.42 * unit, 0], [6.5, base + 1.42 * unit, 0], color=YELLOW, stroke_width=3)
            self.play(Create(line), run_time=0.5)
        self.clear_all(run_time=0.4)
