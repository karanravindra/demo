from video.shared import *

# validation loss of one record 91 run (step, loss), from its log
STEPS = [250, 500, 750, 1000, 1250, 1315]
LOSS = [4.4857, 4.1098, 3.6735, 3.4190, 3.2962, 3.2741]


class Chapter(Narrated):
    def construct(self):
        with self.beat("race"):
            self.play(FadeIn(T("2024", 44, FG).move_to([-6.1, 2.6, 0])), run_time=0.3)
            self.until("45 minutes")
            bar = Rectangle(width=0.02, height=1.1, stroke_width=0, fill_color=YELLOW, fill_opacity=0.92).move_to([-6.6, 1.5, 0], aligned_edge=LEFT)
            full = Rectangle(width=13.2, height=1.1, stroke_width=0, fill_color=YELLOW, fill_opacity=0.92).move_to([-6.6, 1.5, 0], aligned_edge=LEFT)
            self.add(bar)
            self.play(Transform(bar, full, rate_func=linear), run_time=1.6)
            self.play(FadeIn(T("45 minutes", 56, YELLOW).move_to([4.9, 2.65, 0]), shift=UP * 0.2), run_time=0.4)
            self.until("small language model")
            chips = VGroup(*[Square(0.5, color=BLUE, stroke_width=3, fill_color=PANEL, fill_opacity=1) for _ in range(8)]).arrange(RIGHT, buff=0.18).move_to([-0.2, 2.65, 0])
            self.play(LaggedStart(*[FadeIn(c, scale=0.5) for c in chips], lag_ratio=0.12), run_time=0.8)
            self.until("the record today")
            self.play(FadeIn(T("today", 44, FG).move_to([-6.0, -0.4, 0])), run_time=0.3)
            self.until("under 40")
            sliver = Rectangle(width=13.2 * 39.9 / 2700, height=1.1, stroke_width=0, fill_color=YELLOW, fill_opacity=0.92).move_to([-6.6, -1.5, 0], aligned_edge=LEFT)
            self.play(GrowFromEdge(sliver, LEFT), run_time=0.3)
            self.play(FadeIn(T("39.9 seconds", 72, YELLOW).move_to([-3.6, -1.5, 0]), shift=RIGHT * 0.4), run_time=0.4)
        self.clear_all(run_time=0.35)

        axes = Axes(x_range=[250, 1315, 250], y_range=[3.1, 4.6, 0.5], x_length=10.5, y_length=5.2,
                    axis_config={"color": DIM, "include_tip": False, "stroke_width": 2}).move_to([-0.7, -0.2, 0])
        at = ValueTracker(250)
        f = lambda s: float(np.interp(s, STEPS, LOSS))
        target = DashedLine(axes.c2p(250, 3.28), axes.c2p(1315, 3.28), color=GREEN, stroke_width=4)
        with self.beat("rules"):
            self.play(Create(axes), FadeIn(T("loss", 36, DIM).move_to([-5.5, 2.85, 0])),
                      FadeIn(T("training steps", 32, DIM).move_to([3.2, -3.3, 0])), run_time=0.5)
            watch = Stopwatch(0.75).move_to([3.3, 2.1, 0])
            line = always_redraw(lambda: VMobject(color=BLUE, stroke_width=7).set_points_as_corners(
                [axes.c2p(s, f(s)) for s in np.linspace(250, max(at.get_value(), 251), 60)]))
            dot = always_redraw(lambda: Dot(axes.c2p(at.get_value(), f(at.get_value())), radius=0.13, color=FG))
            self.until("same text")
            self.add(line, dot)
            self.play(FadeIn(watch), run_time=0.3)
            self.play(at.animate(rate_func=linear).set_value(1000), watch.spin(1.6, rate_func=linear), run_time=2.0)
            self.until("the clock stops")
            self.play(Create(target), FadeIn(T("3.28", 40, GREEN).next_to(target, RIGHT, buff=0.35)), run_time=0.5)
            self.play(at.animate(rate_func=linear).set_value(1315), watch.spin(0.7, rate_func=linear), run_time=1.3)
            self.play(Flash(dot, color=GREEN), watch.face.animate.set_stroke(GREEN), run_time=0.5)
        self.clear_all(run_time=0.35)

        lanes = Lanes()
        with self.beat("five"):
            self.play(FadeIn(lanes), run_time=0.4)
            self.until("five fastest")
            self.play(lanes.race(), run_time=2.6)
            self.until("number five")
            self.play(LaggedStart(*[Indicate(lanes.tag[r][0], scale_factor=1.2, color=YELLOW) for r in TIMES], lag_ratio=0.25), run_time=1.2)
            self.until("last jump")
            y = lanes.ys[92]
            a, b = LANE_X + TIMES[92] * LANE_U, LANE_X + TIMES[91] * LANE_U
            gap = DashedVMobject(Rectangle(width=b - a - 1.45, height=0.62, color=GREEN, stroke_width=3).move_to([(a + b) / 2 + 0.72, y, 0]), num_dashes=40)
            self.play(Create(gap), run_time=0.5)
            self.play(FadeIn(T("−27.7 s", 34, GREEN).move_to(gap)), run_time=0.4)
        self.clear_all(run_time=0.35)
