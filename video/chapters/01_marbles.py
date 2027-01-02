from video.shared import *


class Chapter(Narrated):
    def construct(self):
        w = World([MANY[-1], FLAT], 400)
        self.add(w.land, w.note)
        w.marbles.clear_updaters()
        home = [d.get_center() for d in w.marbles]
        w.marbles.shift(UP * 7)

        with self.beat("drop"):
            self.play(LaggedStart(*[d.animate(rate_func=rush_into).move_to(h) for d, h in zip(w.marbles, home)],
                                  lag_ratio=0.02), run_time=1.1)
            w.marbles.add_updater(w._marbles)
            self.add(w.marbles)
            self.until("roll")
            self.add(w.steps)
            self.play(glide(w.k, 16, 2.4, linear))
            left = int((w.px[0][16] < 0).sum())
            tags = VGroup(T(f"{left} marbles", 44, ORANGE).move_to([-3.6, 1.2, 0]),
                          T(f"{MARBLES - left} marbles", 44, ORANGE).move_to([3.4, 1.2, 0]))
            self.until("seven")
            self.play(FadeIn(tags[0], shift=DOWN * 0.3), run_time=0.45)
            self.until("left")
            self.play(FadeIn(tags[1], shift=DOWN * 0.3), run_time=0.45)

        with self.beat("match"):
            self.play(FadeOut(tags), run_time=0.35)
            self.play(Create(w.pile), FadeIn(w.shelf), run_time=0.7)
            data = T("data", 40, BLUE).move_to([-4.6, 2.3, 0])
            self.until("data")
            self.play(GrowFromEdge(w.blue, DOWN), FadeIn(data), run_time=0.6)
            self.until("every marble")
            w.marbles.clear_updaters()
            self.play(LaggedStart(*[d.animate(rate_func=there_and_back).shift(UP * 0.5) for d in w.marbles[::3]],
                                  lag_ratio=0.15), run_time=1.5)
            w.marbles.add_updater(w._marbles)
            self.add(w.marbles)

        with self.beat("clock"):
            world = [*w.ground(), *w.plot(), w.steps, data]
            for m in (w.land, w.marbles, w.pile, w.steps[1]):
                m.suspend_updating()
            self.play(*[FadeOut(m) for m in world], run_time=0.4)
            line = Line([-5, -0.2, 0], [5, -0.2, 0], color=DIM, stroke_width=8)
            rng = np.random.default_rng(5)
            goal = np.array([[x, y] for x in np.linspace(-1, 1, 9) for y in np.linspace(-1, 1, 9)])
            face = ["..#####..", ".#.....#.", "#..#.#..#", "#..#.#..#", "#.......#", "#.#...#.#", "#..###..#", ".#.....#.", "..#####.."]
            on = [face[8 - round((y + 1) * 4)][round((x + 1) * 4)] == "#" for x, y in goal]
            time = ValueTracker(0)
            noise = np.clip(rng.normal(0, 0.45, goal.shape), -0.8, 0.8)
            pix = VGroup(*[Dot(radius=0.1, color=ORANGE if o else PANEL) for o in on])

            def drift(group):
                a = time.get_value()
                for d, g, n in zip(group, goal, noise):
                    q = g * 1.1 + (1 - a) * n * 1.1
                    d.move_to([-5 + 10 * a + q[0] * 0.9, 1.9 + q[1] * 0.9, 0])
            pix.add_updater(drift).update()
            ride = Line([-5, -0.2, 0], [-4.99, -0.2, 0], color=YELLOW, stroke_width=12)
            ride.add_updater(lambda r: r.put_start_and_end_on([-5, -0.2, 0], [-4.98 + 9.98 * time.get_value(), -0.2, 0]))
            ends = VGroup(T("noise", 40).move_to([-5, -0.95, 0]), T("picture", 40).move_to([5, -0.95, 0]),
                          T("diffusion and flow models", 36, DIM).move_to([0, -2.3, 0]))
            self.until("clock")
            self.play(FadeIn(line, ride, ends, pix), run_time=0.5)
            self.until("noise to picture")
            self.play(glide(time, 1, 2.6, linear))
            self.until("ride is over")
            stop = Line([5, 0.5, 0], [5, -0.55, 0], color=RED, stroke_width=12)
            self.play(GrowFromEdge(stop, UP), run_time=0.35)
            pix.clear_updaters()
            ride.clear_updaters()

        with self.beat("stay"):
            self.play(FadeOut(line, ride, ends, pix, stop), run_time=0.35)
            self.play(*[FadeIn(m) for m in world], run_time=0.4)
            for m in (w.land, w.marbles, w.pile, w.steps[1]):
                m.resume_updating()
            self.until("rolling")
            self.play(glide(w.k, 100, 2.0, linear))
            self.until("even four")
            self.play(glide(w.k, 300, 2.2, linear))
            self.until("the pile")
            self.play(glide(w.k, 400, 1.2, linear))

        with self.beat("sculpt"):
            self.until("sculpt")
            self.play(glide(w.m, 1, 1.3), glide(w.k, 0, 1.3))
            self.until("bag of examples")
            self.play(w.blue.animate(rate_func=there_and_back).set_fill(BLUE, 0.9), run_time=0.8)
            self.play(glide(w.k, 10, 1.2, linear))
        self.clear_all(run_time=0.4)
