from video.shared import *

MAPS = [(3.923798038567, -6.095026865488, 3.905234618423), (3.278126713798, -3.328923386476, 0.989127286973),
        (3.505298394150, -5.137358782410, 1.968325560615), (2.815058591845, -3.685181239622, 1.417196497642),
        (2.245503932403, -2.443826979899, 0.963091710461), (2.256537145403, -2.166840097229, 0.929501253245)]
SIGMA = np.array([3.0, 1.7, 1.1, 0.6, 0.35, 0.2, 0.1, 0.05])
SIGMA = SIGMA / (1.05 * np.linalg.norm(SIGMA))  # normalised the way the record does it
BILL = [("sampling", 8.40), ("table", 7.05), ("Anvil", 5.08), ("8-bit", 4.96), ("attention", 3.82), ("replay", 2.99), ("the rest", 1.68)]


class Chapter(Narrated):
    def construct(self):
        bars = Bars(SIGMA, None, ORANGE, unit=3.6, width=1.0, gap=0.45).place(0, -2.8)
        with self.beat("push"):
            self.until("optimizer")
            self.play(FadeIn(bars), FadeIn(T("how strongly one update pushes in eight directions", 36, DIM).move_to([0, 3.4, 0])), run_time=0.5)
            self.until("evens")
            one = DashedLine([-6.0, 0.8, 0], [6.0, 0.8, 0], color=GREEN, stroke_width=4)
            self.play(Create(one), FadeIn(T("1", 46, GREEN).move_to([6.4, 0.8, 0])), run_time=0.5)
            self.until("in steps")
            s, tag = SIGMA.copy(), None
            for k, (a, b, c) in enumerate(MAPS):
                s = s * (a + b * s**2 + c * s**4)
                if tag:
                    self.remove(tag)
                tag = T(f"step {k + 1} of 6", 40, ORANGE).move_to([0, 2.75, 0])
                self.add(tag)
                self.play(*bars.to(s), run_time=0.62)
        self.clear_all(run_time=0.35)

        n = 220
        rng = np.random.default_rng(11)
        truth = 1.1 * np.sin(np.linspace(0, 2.2 * PI, n)) * np.linspace(1, 0.5, n)
        raw = truth + rng.normal(0, 0.75, n)
        ema = lambda b: np.array([v := 0.0] + [v := b * v + (1 - b) * g for g in raw[1:]])
        fast, slow = ema(0.85), ema(0.98)
        mix = 0.4385 * fast + 0.5615 * slow
        X = np.linspace(-6.2, 6.2, n)
        at = ValueTracker(2)
        draw = lambda ys, color, w, op=1: always_redraw(lambda: VMobject(color=color, stroke_width=w, stroke_opacity=op).set_points_as_corners(
            [[X[i], 1.05 * ys[i] - 0.3, 0] for i in range(int(at.get_value()))]))
        with self.beat("rails"):
            name = T("Anvil", 64, ORANGE).move_to([0, 3.2, 0])
            self.add(draw(raw, DIM, 2, 0.6))
            self.play(at.animate(rate_func=linear).set_value(40), FadeIn(note("simulated gradient, real averaging rates")), run_time=0.6)
            self.until("Anvil")
            self.play(GrowFromCenter(name), run_time=0.4)
            self.until("retunes")
            self.play(at.animate(rate_func=linear).set_value(85), run_time=0.9)
            self.until("two memories")
            self.play(at.animate(rate_func=linear).set_value(120), run_time=0.9)
            self.until("one quick")
            self.add(draw(fast, BLUE, 6))
            self.play(FadeIn(T("quick", 40, BLUE).move_to([-5.6, 3.2, 0])), at.animate(rate_func=linear).set_value(145), run_time=0.5)
            self.until("one slow")
            self.add(draw(slow, YELLOW, 6))
            self.play(FadeIn(T("slow", 40, YELLOW).move_to([-3.9, 3.2, 0])), at.animate(rate_func=linear).set_value(170), run_time=0.5)
            self.add(draw(mix, ORANGE, 9))
            self.play(at.animate(rate_func=linear).set_value(n), run_time=0.8)
        self.clear_all(run_time=0.35)

        with self.beat("replay"):
            def block(w, c):
                return Rectangle(width=w, height=1.3, stroke_width=0, fill_color=c, fill_opacity=0.9)
            row = VGroup()
            for _ in range(6):
                row.add(block(0.62, RED), block(1.3, BLUE))
            row.arrange(RIGHT, buff=0.06).move_to([0, 0.2, 0])
            key = VGroup(T("Python calls", 40, RED), T("GPU works", 40, BLUE)).arrange(RIGHT, buff=1.2).move_to([0, 2.5, 0])
            self.until("records")
            self.play(LaggedStart(*[FadeIn(b, shift=RIGHT * 0.3) for b in row], lag_ratio=0.15), FadeIn(key), FadeIn(note("schematic")), run_time=1.3)
            self.until("just replay")
            work = VGroup(*row[1::2])
            self.play(*[b.animate.shift(UP * 1.2).set_opacity(0) for b in row[0::2]], run_time=0.5)
            tight = work.copy().arrange(RIGHT, buff=0.06).move_to([row.get_left()[0], 0.2, 0], aligned_edge=LEFT)
            self.play(Transform(work, tight), run_time=0.5)
            self.until("waiting")
            saved = DoubleArrow([work.get_right()[0], 0.2, 0], [row.get_right()[0] + 0.1, 0.2, 0], color=GREEN, buff=0.1, stroke_width=6)
            saved = DoubleArrow([tight.get_right()[0], 0.2, 0], [5.95, 0.2, 0], color=GREEN, buff=0.1, stroke_width=6)
            self.play(GrowFromCenter(saved), FadeIn(T("saved", 40, GREEN).next_to(saved, DOWN, buff=0.3)), run_time=0.5)
        self.clear_all(run_time=0.35)

        U, base, w = 0.075, -2.75, 1.25
        xs = [-6.1 + 1.525 * i for i in range(9)]
        col = lambda i, lo, hi, c: Rectangle(width=w, height=(hi - lo) * U, stroke_width=0, fill_color=c, fill_opacity=0.92).move_to([xs[i], base + lo * U, 0], aligned_edge=DOWN)
        with self.beat("bill"):
            first = col(0, 0, 73.9, YELLOW)
            self.play(FadeIn(Line([-6.9, base, 0], [6.9, base, 0], color=DIM, stroke_width=3)), GrowFromEdge(first, DOWN),
                      FadeIn(T("73.9", 36, YELLOW).next_to(first, UP, buff=0.12)), FadeIn(T("before", 28, DIM).move_to([xs[0], base - 0.35, 0])), run_time=0.5)
            self.until("The author")
            top, blocks = 73.9, []
            for i, (name, d) in enumerate(BILL):
                b = col(i + 1, top - d, top, GREEN)
                v = T(f"−{d:.1f}", 32, GREEN).next_to(b, UP, buff=0.1)
                blocks.append(b)
                self.play(FadeIn(b, shift=DOWN * 0.3), FadeIn(v), FadeIn(T(name, 28, DIM).move_to([xs[i + 1], base - 0.35, 0])), run_time=0.42)
                top -= d
            end = col(8, 0, 39.9, YELLOW)
            self.play(GrowFromEdge(end, DOWN), FadeIn(T("39.9", 36, YELLOW).next_to(end, UP, buff=0.12)), FadeIn(T("after", 28, DIM).move_to([xs[8], base - 0.35, 0])),
                      FadeIn(T("seconds, estimated by the author's own removal tests", 28, DIM).move_to([2.6, 3.4, 0])), run_time=0.4)
            self.until("came out on top")
            self.play(*[b.animate.set_fill(ORANGE) for b in blocks[:2]], run_time=0.5)
        self.clear_all(run_time=0.35)
