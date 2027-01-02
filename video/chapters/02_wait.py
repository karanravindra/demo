from video.shared import *


class Chapter(Narrated):
    def construct(self):
        w = World([FLAT, 2.5 * ONE[0]], 300)
        self.add(w.land, w.note)
        at = ValueTracker(-5.5)

        def top():
            x = at.get_value()
            return np.array([x, heights(w.weights(), np.array([x / SX]))[0], 0])
        probe = Arrow([0, -1, 0], [0, 1, 0], color=YELLOW, buff=0, stroke_width=7)
        probe.add_updater(lambda a: a.put_start_and_end_on([top()[0], GROUND - 0.45, 0], top()))
        height = Integer(0, mob_class=Text, font_size=40, color=YELLOW)
        network = card("neural network", GREEN, width=4.2, height=1.1, size=40).move_to([0, 2.9, 0])

        with self.beat("energy") as t:
            self.until("neural network")
            self.play(GrowFromCenter(network), run_time=0.5)
            self.play(glide(w.m, 1, 0.9))
            self.until("how high")
            self.play(FadeIn(probe), run_time=0.3)
            self.play(glide(at, 4.6, 2.3))
            word = T("energy", 48, YELLOW).add_updater(lambda m: m.next_to(probe, UP, buff=0.6)).update()
            self.until("height")
            self.play(glide(at, 1.5, 0.9))
            self.until("energy")
            self.play(FadeIn(word, scale=0.6), run_time=0.4)

        name = name_tag("Langevin dynamics", ORANGE, (0, 2.9, 0), 48)
        with self.beat("roll"):
            word.clear_updaters()
            probe.clear_updaters()
            self.play(FadeOut(probe, word, network), FadeIn(w.marbles), FadeIn(w.steps), run_time=0.4)
            self.until("roll")
            self.play(glide(w.k, 12, 1.8, linear))
            self.until("Langevin")
            self.play(FadeIn(name, shift=DOWN * 0.3), run_time=0.45)
            self.play(glide(w.k, 30, 1.2, linear))
            self.until("collecting")
            self.play(glide(w.k, 45, 1.3, linear))

        glass = VGroup(Triangle(color=YELLOW, fill_opacity=0.9, stroke_width=3).scale(0.42).rotate(PI).shift(UP * 0.38),
                       Triangle(color=YELLOW, fill_opacity=0.15, stroke_width=3).scale(0.42).shift(DOWN * 0.38)).move_to([5.7, 3.0, 0])
        with self.beat("old"):
            self.play(FadeOut(name), run_time=0.35)
            self.play(Create(w.pile), FadeIn(w.shelf), FadeIn(w.blue), run_time=0.5)
            self.until("completely")
            self.play(FadeIn(glass), run_time=0.3)
            self.play(glide(w.k, 110, 0.7, linear))
            self.until("you roll")
            self.play(glide(w.k, 180, 0.6, linear), Rotate(glass, PI))
            self.until("and you roll")
            self.play(glide(w.k, 260, 0.7, linear), Rotate(glass, PI))
            self.until("wait")
            self.play(glide(w.k, 300, 0.6, linear), Rotate(glass, PI))

        with self.beat("bias"):
            self.until("stop early")
            self.play(glide(w.k, 3, 0.9), FadeOut(glass))
            self.until("never finished")
            self.play(w.pile.animate(rate_func=there_and_back).set_stroke(width=11), run_time=0.7)
            self.until("wrong")
            self.play(w.pile.animate.set_stroke(RED), run_time=0.5)
        self.clear_all(run_time=0.4)
