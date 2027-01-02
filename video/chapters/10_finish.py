from video.shared import *


class Chapter(Narrated):
    def construct(self):
        sq = Square(3.4, stroke_width=0, fill_color=PURPLE, fill_opacity=0.9).move_to([-4.2, -1.1, 0])
        speck = Square(3.4 * (0.124 / 65) ** 0.5, stroke_width=0, fill_color=BLUE, fill_opacity=1).move_to([-1.9, -2.72, 0])
        with self.beat("doubt"):
            self.play(FadeIn(sq), FadeIn(speck), run_time=0.4)
            self.until("commenters")
            def bubble(x, y, s):
                box = RoundedRectangle(width=1.7, height=1.0, corner_radius=0.3, color=FG, stroke_width=3, fill_color=PANEL, fill_opacity=1).move_to([x, y, 0])
                tail = Triangle(color=FG, stroke_width=0, fill_color=FG, fill_opacity=1).scale(0.16).rotate(PI).next_to(box, DOWN, buff=0)
                return VGroup(box, tail, T(s, 50, FG).move_to(box))
            bubbles = [bubble(-5.6, 2.3, "!"), bubble(-3.4, 2.9, "?!"), bubble(-1.3, 1.9, "?")]
            self.play(LaggedStart(*[GrowFromEdge(b, DOWN) for b in bubbles], lag_ratio=0.3), run_time=0.9)
            self.until("size of that")
            self.play(Indicate(sq, scale_factor=1.06, color=PURPLE), run_time=0.6)
            self.until("one small target")
            small = tile("3.28", GREEN, 44).move_to([1.3, -2.3, 0])
            self.play(FadeIn(small, scale=0.7), run_time=0.4)
            self.until("bigger models")
            big = DashedVMobject(RoundedRectangle(width=4.0, height=5.6, corner_radius=0.3, color=BLUE, stroke_width=5), num_dashes=50).move_to([4.6, 0, 0])
            self.play(Create(big), run_time=0.6)
            self.play(FadeIn(T("?", 150, BLUE).move_to(big)), run_time=0.3)
        self.clear_all(run_time=0.35)

        lanes = Lanes(tuple(TIMES), y=2.9, gap=1.1)
        y = -2.75
        with self.beat("next"):
            self.play(FadeIn(lanes), run_time=0.4)
            self.until("may not last")
            self.play(Indicate(lanes.fill_[92], scale_factor=1.04, color=YELLOW), run_time=0.5)
            self.until("open submissions")
            ghost = DashedVMobject(Rectangle(width=25.9 * LANE_U, height=0.62, color=DIM, stroke_width=4).move_to([LANE_X, y, 0], aligned_edge=LEFT), num_dashes=36)
            tag = T("not accepted yet", 30, DIM).move_to([-5.3, y, 0])
            self.play(Create(ghost), FadeIn(tag), run_time=0.7)
            self.until("26")
            num = T("about 26, claimed", 34, DIM).next_to(ghost, RIGHT, buff=0.2)
            self.play(FadeIn(num, shift=LEFT * 0.3), run_time=0.4)

        with self.beat("recap"):
            self.play(FadeOut(ghost), FadeOut(tag), FadeOut(num), run_time=0.3)
            self.until("45 minutes")
            self.play(*[lanes.fill_[r].animate.set_fill(YELLOW, 0.35) for r in TIMES], run_time=0.5)
            for r, cue in zip(TIMES, ("partial", "rougher", "narrower", "no impossible", "one enormous")):
                self.until(cue)
                self.play(lanes.fill_[r].animate.set_fill(GREEN, 0.95), lanes.num[r].animate.set_color(GREEN), run_time=0.4)
        self.clear_all(run_time=0.35)

        with self.beat("end"):
            row = sentence(-0.9, 54)
            last = tile("playground", GREEN, 54).next_to(row, RIGHT, buff=0.18)
            VGroup(row, last).set_x(0)
            watch = Stopwatch(0.85).move_to([-1.5, 1.7, 0])
            self.play(FadeIn(row), FadeIn(watch), run_time=0.4)
            self.until("made it")
            self.play(watch.spin(1, rate_func=linear), run_time=0.7)
            self.until("playground")
            self.play(FadeIn(last, shift=LEFT * 1.2), watch.spin(0.67), run_time=0.5)
            self.play(watch.face.animate.set_stroke(GREEN), FadeIn(T("39.9 s", 72, YELLOW).move_to([1.2, 1.7, 0])), run_time=0.5)
            self.until("explain it")
            self.play(LaggedStart(*[w.animate(rate_func=there_and_back).shift(UP * 0.2) for w in [*row, last]], lag_ratio=0.12), run_time=1.0)
        self.clear_all(run_time=0.5)
