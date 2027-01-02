from video.shared import *

STAGES = [FLAT, ONE[0], ONE[1], ONE[2], ONE[4], ONE[10], ONE[40], ONE[-1]]


class Chapter(Narrated):
    def construct(self):
        w = World(STAGES, 8)
        self.add(*w.ground(), *w.plot(), w.steps)

        with self.beat("idea"):
            self.until("Roll")
            self.play(glide(w.k, 8, 1.6, linear))
            self.until("eight")
            self.play(Indicate(w.steps, scale_factor=1.2, color=YELLOW), run_time=0.5)
            self.until("actually are")
            self.play(w.pile.animate(rate_func=there_and_back).set_stroke(width=11), run_time=0.7)
            self.until("fix that")
            self.play(FadeIn(w.meter, shift=LEFT * 0.3), run_time=0.5)

        x = w.px[0][8]
        w.push = 0.6 * toy.drift(x, toy.data(400, np.random.default_rng(1)), (0.3, 1.5))
        spots = w.spot(x)
        order = np.argsort(x)[2::4]
        arrows = VGroup(*[Arrow(spots[i] + UP * (0.25 + 0.22 * (n % 3)),
                                spots[i] + UP * (0.25 + 0.22 * (n % 3)) + RIGHT * SX * w.push[i], buff=0, color=BLUE,
                                stroke_width=5, tip_length=0.16, max_tip_length_to_length_ratio=0.5)
                          for n, i in enumerate(order) if abs(w.push[i]) > 0.12])
        with self.beat("pull"):
            self.until("pulled")
            self.play(LaggedStart(*[GrowArrow(a) for a in arrows], lag_ratio=0.1), run_time=0.9)
            self.until("real examples")
            self.play(w.blue.animate(rate_func=there_and_back).set_fill(BLUE, 0.85), run_time=0.7)
            self.until("pushed away")
            self.play(Indicate(w.marbles, scale_factor=1.0, color=YELLOW), run_time=0.6)
            self.until("spills")
            self.play(glide(w.lean, 1, 0.9), FadeOut(arrows))

        with self.beat("ground"):
            self.until("can't")
            self.play(glide(w.lean, 0, 0.6))
            self.until("move the ground")
            self.play(w.land.animate(rate_func=there_and_back).set_stroke(width=11), run_time=0.6)
            self.until("ground sinks")
            self.play(glide(w.m, 1, 1.6))

        with self.beat("train") as t:
            self.play(glide(w.m, 4, 0.5 * t, linear))
            self.until("carve")
            self.play(glide(w.m, 6, 1.4, linear))
            self.until("drains")
            self.play(glide(w.m, 7, 1.0))

        one = int(np.argmin(np.abs(w.px[7][8] - toy.MU[0]) - 0.9 * np.minimum(w.px[7][0] - w.px[7][8], 1.6)))
        trail = w.px[7][:, one]
        ghosts = VGroup(*[Dot(p, radius=0.13, color=YELLOW).set_stroke(BG, 2) for p in w.spot(trail)])
        with self.beat("blame"):
            self.play(FadeOut(w.pile, w.blue, w.shelf, w.meter), run_time=0.4)
            self.until("This marble")
            w.marbles.clear_updaters()
            self.play(*dim(*w.marbles), FadeIn(ghosts[-1], scale=2), run_time=0.5)
            self.until("eight steps")
            self.play(LaggedStart(*[FadeIn(g, scale=0.4) for g in ghosts[:-1]], lag_ratio=0.5), run_time=1.4)
            self.until("which")
            self.play(LaggedStart(*[Indicate(g, scale_factor=1.25, color=RED) for g in ghosts[:-1]], lag_ratio=0.3),
                      run_time=1.2)

        bars = Bars([0.125] * 8, [str(i) for i in range(1, 9)], YELLOW, unit=3.2, width=0.85, gap=0.35).place(0, 1.3)
        title = T("share of the update each step gets", 34, DIM).move_to([2.6, 3.4, 0])
        note = T("bar heights are schematic", 28, DIM).move_to(w.note)
        steep = np.array([0.55, 0.25, 0.1, 0.04, 0.025, 0.015, 0.01, 0.01])
        with self.beat("exact"):
            self.play(FadeIn(bars), FadeIn(title), run_time=0.5)
            self.play(FadeOut(w.note), run_time=0.3)
            self.play(FadeIn(note), run_time=0.3)
            self.until("earliest")
            self.play(*bars.to(steep), run_time=0.8)
            self.until("ninety")
            brace = T("about 90%", 40, RED).move_to([0.6, 2.5, 0])
            self.play(FadeIn(brace, shift=LEFT * 0.3), *[bars.bars[i].animate.set_fill(RED) for i in range(3)], run_time=0.5)
            self.until("expensive")
            self.play(Indicate(ghosts, scale_factor=1.1, color=RED), run_time=0.6)

        with self.beat("direct"):
            self.until("shortcut")
            self.play(FadeOut(brace), *[b.animate.set_fill(YELLOW) for b in bars.bars[:3]], run_time=0.4)
            self.until("same message")
            notes = VGroup(*[ghosts[-1].copy().set_color(BLUE) for _ in range(8)])
            self.play(LaggedStart(*[n.animate(path_arc=0.8).move_to(g) for n, g in zip(notes, ghosts[:-1])],
                                  lag_ratio=0.08), run_time=0.9)
            self.until("every step")
            self.play(*bars.to([0.125] * 8), run_time=0.6)
        self.clear_all(run_time=0.4)
