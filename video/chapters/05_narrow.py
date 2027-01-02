from video.shared import *

LOOK = [0.15, 0.95, 0.75, 0.3]  # illustrative attention


class Chapter(Narrated):
    def construct(self):
        row = sentence(-0.9, 56)
        last = row[4]
        with self.beat("jobs"):
            self.play(FadeIn(row), FadeIn(note()), run_time=0.4)
            self.until("two jobs")
            self.play(LaggedStart(*[glow(w, BLUE) for w in row], lag_ratio=0.2), run_time=0.9)
            self.until("Queries and keys")
            self.play(glow(last, ORANGE), run_time=0.5)
            beams = VGroup(*[ArcBetweenPoints(last.get_top(), row[i].get_top(), angle=PI * 0.6, color=ORANGE, stroke_width=2 + 7 * LOOK[i]) for i in range(4)])
            self.play(LaggedStart(*[Create(b) for b in beams], lag_ratio=0.25), run_time=1.1)
            self.play(FadeIn(T("queries and keys: where to look", 40, ORANGE).move_to([0, 3.3, 0])), run_time=0.4)
            self.until("values carry")
            packs = VGroup(*[RoundedRectangle(width=0.35 + LOOK[i], height=0.5, corner_radius=0.1, stroke_width=0, fill_color=BLUE, fill_opacity=1).move_to(row[i].get_top()) for i in range(1, 4)])
            back = [ArcBetweenPoints(row[i].get_top(), last.get_top(), angle=-PI * 0.6) for i in range(1, 4)]
            self.play(FadeIn(T("values: what comes back", 40, BLUE).move_to([0, -3.0, 0])), run_time=0.3)
            self.play(LaggedStart(*[MoveAlongPath(p, b) for p, b in zip(packs, back)], lag_ratio=0.25), run_time=1.4)
            self.play(FadeOut(packs), glow(last, BLUE), run_time=0.6)
        self.clear_all(run_time=0.35)

        strips = VGroup(*[cells(32, c) for c in (ORANGE, ORANGE, BLUE)]).arrange(DOWN, buff=1.25).move_to([0.2, 0, 0])
        names = VGroup(*[T(n, 44, c).move_to([-6.0, s.get_y(), 0]) for n, c, s in zip(("query", "key", "value"), (ORANGE, ORANGE, BLUE), strips)])
        nums = [T("128", 46, FG).move_to([6.1, s.get_y(), 0]) for s in strips]
        with self.beat("question"):
            self.play(FadeIn(names), *[FadeIn(s, shift=RIGHT * 0.4) for s in strips], run_time=0.6)
            self.until("really need")
            self.play(strips[0].animate(rate_func=wiggle).shift(RIGHT * 0.15), strips[1].animate(rate_func=wiggle).shift(RIGHT * 0.15), run_time=0.7)
            self.until("the message")
            self.play(LaggedStart(*[FadeIn(n) for n in nums], lag_ratio=0.3), run_time=0.7)

        with self.beat("shrink"):
            self.until("says no")
            self.play(Indicate(names[0], scale_factor=1.15, color=ORANGE), Indicate(names[1], scale_factor=1.15, color=ORANGE), run_time=0.6)
            self.until("drop")
            self.play(*[LaggedStart(*[c.animate(rate_func=rush_into).shift(DOWN * 0.8).set_opacity(0) for c in s[:23:-1]], lag_ratio=0.12) for s in strips[:2]], run_time=1.0)
            self.until("96")
            self.play(*[FadeOut(n) for n in nums[:2]], run_time=0.2)
            self.play(*[FadeIn(T("96", 46, ORANGE).move_to(n), scale=1.4) for n in nums[:2]], run_time=0.35)
            self.until("values keep")
            self.play(Indicate(nums[2], scale_factor=1.15, color=BLUE), run_time=0.4)
            self.play(LaggedStart(*[c.animate(rate_func=there_and_back).shift(UP * 0.15) for c in strips[2]], lag_ratio=0.04), run_time=1.1)
        self.clear_all(run_time=0.35)

        with self.beat("root"):
            three = card(T("3", 110), BLUE, width=2.4, height=2.4).move_to([-3.6, 0.2, 0])
            nine = card(T("9", 110), ORANGE, width=2.4, height=2.4).move_to([3.0, 0.2, 0])
            arrow = Arrow(three.get_right() + UP * 0.5, nine.get_left() + UP * 0.5, color=FG, buff=0.25, stroke_width=6)
            self.until("stingy")
            self.play(FadeIn(three, scale=0.8), run_time=0.4)
            self.until("squares")
            self.play(GrowArrow(arrow), FadeIn(T("square", 40, DIM).next_to(arrow, UP, buff=0.15)), run_time=0.4)
            self.play(TransformFromCopy(three, nine), run_time=0.5)
            self.until("only stores")
            ghost = DashedVMobject(three[0].copy().set_fill(opacity=0), num_dashes=36).set_color(DIM)
            self.play(three.animate(rate_func=rush_into).shift(DOWN * 2.5).set_opacity(0), FadeIn(ghost), run_time=0.6)
            self.until("takes the root")
            back = Arrow(nine.get_left() + DOWN * 0.5, ghost.get_right() + DOWN * 0.5, color=ORANGE, buff=0.25, stroke_width=6)
            self.play(GrowArrow(back), FadeIn(M("sqrt(9)", 54, ORANGE).next_to(back, DOWN, buff=0.15)), run_time=0.5)
            self.play(FadeIn(T("3", 110).move_to(ghost), shift=LEFT * 0.6), run_time=0.5)
        self.clear_all(run_time=0.35)

        with self.beat("time90"):
            rows = VGroup(*[cells(16, BLUE, 0.42, 0.07) for _ in range(2)]).arrange(DOWN, buff=1.3).move_to([1.2, 0.2, 0])
            tags = VGroup(*[T(n, 40).move_to([-5.0, r.get_y(), 0]) for n, r in zip(("attention", "MLP, backward"), rows)])
            self.play(FadeIn(rows), FadeIn(tags), run_time=0.3)
            self.until("attention")
            drop = lambda r: LaggedStart(*[c.animate.shift(DOWN * 0.6).set_opacity(0) for c in r[:7:-1]], lag_ratio=0.1)
            self.play(drop(rows[0]), VGroup(*rows[0][:8]).animate.set_color(ORANGE), run_time=0.6)
            self.until("backward")
            self.play(drop(rows[1]), VGroup(*rows[1][:8]).animate.set_color(ORANGE), run_time=0.6)
            finish(self, 90, (88, 89), "nearly", gain="−5.8")
        self.clear_all(run_time=0.35)
