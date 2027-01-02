from video.shared import *

rng = np.random.default_rng(7)
MARKS = sorted({s * (1 + m / 8) * 2.0 ** -e for e in range(1, 7) for m in range(8) for s in (-1, 1)} | {1.0, -1.0, 0.0})
CLOUD = np.clip(rng.normal(0, 0.62, 46), -1.65, 1.65)
CLOUD[:2] = 1.65, -1.55
STEP = np.abs(rng.normal(0, 1, 13)) * 0.62 + 0.35
STEP[8] = 2.1


class Chapter(Narrated):
    def construct(self):
        with self.beat("sixteen"):
            rows = VGroup(*[cells(16, BLUE, 0.55, 0.08) for _ in range(3)]).arrange(DOWN, buff=0.55).move_to([0, -0.1, 0])
            self.until("cost")
            self.play(LaggedStart(*[FadeIn(r, shift=RIGHT * 0.5) for r in rows], lag_ratio=0.3), run_time=0.9)
            self.until("16 bit")
            head = T("16 bits per number", 46, BLUE).move_to([0, 3.0, 0])
            self.play(FadeIn(head), run_time=0.4)
            self.until("8 bit")
            fall = [c for r in rows for c in r[8:]]
            self.play(FadeOut(head), run_time=0.25)
            self.play(LaggedStart(*[c.animate(rate_func=rush_into).shift(DOWN * 2).set_opacity(0) for c in fall], lag_ratio=0.03),
                      FadeIn(T("8 bits", 46, ORANGE).move_to([0, 3.0, 0])), run_time=0.8)
            left = VGroup(*[VGroup(*r[:8]) for r in rows])
            self.until("cheaper")
            self.play(left.animate.set_color(ORANGE).set_x(0), run_time=0.6)
        self.clear_all(run_time=0.35)

        W, S = 3.9, ValueTracker(1.0)
        snap = ValueTracker(0.0)
        near = lambda v: min(MARKS + [0], key=lambda m: abs(m - v))

        def dots():
            out = VGroup()
            for i, v in enumerate(CLOUD):
                x = v * S.get_value()
                x += snap.get_value() * (near(x) - x)
                out.add(Dot([x * W, 0.45 + 0.27 * (i % 7), 0], radius=0.11, color=RED if abs(x) > 1.001 else BLUE))
            return out
        with self.beat("grid"):
            axis = Line([-6.8, -0.6, 0], [6.8, -0.6, 0], color=DIM, stroke_width=3)
            ticks = VGroup(*[Line([m * W, -1.15, 0], [m * W, -0.05, 0], color=ORANGE, stroke_width=3) for m in MARKS])
            cloud = always_redraw(dots)
            self.add(cloud)
            self.play(Create(axis), FadeIn(note("illustrative numbers, real 8-bit spacing")), run_time=0.4)
            self.until("couple of hundred")
            self.play(LaggedStart(*[GrowFromCenter(t) for t in ticks], lag_ratio=0.02), run_time=1.0)
            self.play(FadeIn(T("the values 8 bits can hold", 38, ORANGE).move_to([0, -1.85, 0])), run_time=0.4)
            self.until("scaled")
            self.play(S.animate.set_value(1 / 1.65), run_time=0.8)
            self.play(snap.animate.set_value(1), run_time=0.6)
        cloud.clear_updaters()
        self.clear_all(run_time=0.35)

        xs = np.linspace(-5.2, 5.2, 13)
        base = Line([-6, -3, 0], [6, -3, 0], color=DIM, stroke_width=3)
        bar = lambda i, v: Rectangle(width=0.58, height=v * 1.25, stroke_width=0, fill_color=BLUE, fill_opacity=0.9).move_to([xs[i], -3 + v * 0.625, 0])
        height = ValueTracker(0)
        top = always_redraw(lambda: DashedLine([-6, -3 + height.get_value() * 1.25, 0], [6, -3 + height.get_value() * 1.25, 0], color=YELLOW, stroke_width=5))
        bars = VGroup()
        with self.beat("biggest"):
            title = T("step 41", 44, DIM).move_to([-5.5, 3.2, 0])
            self.play(FadeIn(base), FadeIn(title), FadeIn(note().shift(UP * 6.5)), run_time=0.3)
            self.add(top)
            best = 0
            for i, v in enumerate(STEP):
                b = bar(i, v)
                bars.add(b)
                extra = [height.animate.set_value(v)] if v > best else []
                best = max(best, v)
                self.play(GrowFromEdge(b, DOWN), *extra, run_time=0.27)
            self.until("computed them all")
            self.play(Indicate(bars[8], color=YELLOW, scale_factor=1.05), run_time=0.6)
            self.until("twice")
            sweep = Line([-6, -3, 0], [-6, 1, 0], color=RED, stroke_width=8)
            self.play(FadeIn(sweep), run_time=0.15)
            self.play(sweep.animate(rate_func=rush_into).shift(RIGHT * 3), run_time=0.6)
            self.play(sweep.animate.shift(LEFT * 0.4), run_time=0.2)

        with self.beat("yesterday"):
            self.play(FadeOut(sweep), run_time=0.25)
            self.until("just use")
            self.swap(title, T("step 42", 44, FG).move_to([-5.5, 3.2, 0]))
            now = STEP * rng.uniform(0.86, 1.12, 13)
            self.play(*[Transform(b, bar(i, 0.02)) for i, b in enumerate(bars)], run_time=0.3)
            self.until("headroom")
            self.play(height.animate.set_value(2.1 * 1.8), run_time=0.5)
            self.play(FadeIn(T("last step's biggest × 1.8", 38, YELLOW).move_to([1.2, 2.35, 0])), run_time=0.3)
            self.until("neighbouring")
            for _ in range(4):
                self.play(*[Transform(b, bar(i, v)) for i, (b, v) in enumerate(zip(bars, now))], run_time=0.5)
                now = STEP * rng.uniform(0.86, 1.12, 13)

        with self.beat("time89"):
            finish(self, 89, (88,), "saves about", gain="−0.8")
        self.clear_all(run_time=0.35)
