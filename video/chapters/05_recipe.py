from kit.stage import *
from video.shared import *


class Chapter(Narrated):
    def construct(self):
        x = ValueTracker(0)
        with self.beat("eyes") as t:
            face = always_redraw(lambda: cat(x.get_value(), 1.35).move_to([-4.6, 0.2, 0]))
            pixels = VGroup(*[Square(0.34, stroke_color=BG, stroke_width=1.5, fill_color=FG,
                                     fill_opacity=0.15 + 0.6 * ((i * 7 + j * 5) % 9) / 9)
                              .move_to([-4.6 + (i - 3.5) * 0.34, 0.2 + (j - 3) * 0.34, 0]) for i in range(8) for j in range(7)])
            raw = T("raw pixels", 40, DIM).next_to(pixels, DOWN, buff=0.45)
            self.play(FadeIn(pixels, raw), run_time=0.14 * t)
            cross = Line(pixels.get_corner(DL), pixels.get_corner(UR), color=RED, stroke_width=8)
            self.play(Create(cross), run_time=0.12 * t)
            self.play(FadeOut(pixels, raw, cross), run_time=0.3)
            lens = card("vision model\\ (frozen)", FG, width=3.3, height=2.2, size=40).move_to([0, 0.2, 0])
            judge = T("what the judge sees", 38, YELLOW).move_to([4.6, 2.6, 0])

            def feats():
                a = x.get_value()
                vals = [0.5 + 0.35 * np.tanh(a), 0.85 - 0.5 * min(1, abs(a)), 0.4 + 0.3 * np.sin(1.5 * a),
                        0.2 + 0.5 * min(1, abs(a)), 0.6 - 0.25 * np.tanh(a)]
                return VGroup(*[Rectangle(width=0.4, height=3.2 * v, stroke_width=0, fill_color=YELLOW, fill_opacity=0.85)
                                .move_to([3.6 + 0.52 * i, -1.4 + 1.6 * v, 0]) for i, v in enumerate(vals)])

            bars = always_redraw(feats)
            tag = T("schematic", 28, DIM).to_corner(DR, buff=0.4)
            self.play(FadeIn(face, lens, tag), run_time=0.12 * t)
            self.play(flow(Dot([-3.1, 0.2, 0]), lens, color=FG, count=5, run_time=0.13 * t))
            self.play(FadeIn(bars, judge), run_time=0.08 * t)
            self.play(x.animate.set_value(1.3), run_time=0.17 * t)
            self.play(x.animate.set_value(-1.0), run_time=0.16 * t)

        with self.beat("scratch") as t:
            self.clear_all(0.35)
            acc = ValueTracker(0.5)
            title = T("judge built from scratch", 46, YELLOW).move_to([0, 2.4, 0])
            frame = RoundedRectangle(width=10.2, height=1.1, corner_radius=0.12, color=DIM, stroke_width=3).move_to([0, 0.7, 0])
            bar = always_redraw(lambda: Rectangle(width=max(0.02, 10 * acc.get_value()), height=0.9, stroke_width=0,
                                                  fill_color=YELLOW, fill_opacity=0.85)
                                .move_to([-5 + 5 * acc.get_value(), 0.7, 0]))
            num = always_redraw(lambda: T(f"{round(100 * acc.get_value())}% correct", 60, FG).move_to([0, -0.7, 0]))
            self.play(FadeIn(title, frame, bar, num), run_time=0.4)
            self.play(acc.animate.set_value(0.95), run_time=0.5 * t)
            good = T("better reward?", 46, GREEN).move_to([-3, -2.4, 0])
            bad = T("worse reward?", 46, RED).move_to([3, -2.4, 0])
            self.play(FadeIn(good, shift=UP * 0.3), run_time=0.12 * t)
            self.play(FadeIn(bad, shift=UP * 0.3), run_time=0.12 * t)
            self.play(Indicate(good, color=GREEN, scale_factor=1.1), run_time=0.7)
            self.play(Indicate(bad, color=RED, scale_factor=1.1), run_time=0.7)

        with self.beat("worse") as t:
            self.clear_all(0.35)
            cliff = lambda a: 2.6 / (1 + np.exp(-(a - 3.6) / 0.09))
            slope = lambda a: 2.6 / (1 + np.exp(-(a - 2.4) / 0.75))
            climbers, tracks = [], VGroup()
            for cx, fn, color in ((-3.5, cliff, RED), (3.5, slope, GREEN)):
                xs = np.linspace(0, 5, 200)
                shape = VMobject(stroke_color=YELLOW, stroke_width=7)
                shape.set_points_as_corners([[cx - 2.5 + a, -1.2 + fn(a), 0] for a in xs])
                tracks.add(shape)
                pos = ValueTracker(0.7)
                climbers.append((pos, always_redraw(lambda pos=pos, fn=fn, cx=cx, color=color: Dot(
                    [cx - 2.5 + pos.get_value(), -1.2 + fn(pos.get_value()) + 0.2, 0], radius=0.19, color=ORANGE))))
            names = VGroup(T("spots fakes,\\ but no hint which way", 38, RED).move_to([-3.5, -2.5, 0]),
                           T("points toward real", 38, GREEN).move_to([3.5, -2.3, 0]))
            tag = T("our sketch of the intuition, not data", 28, DIM).to_corner(UR, buff=0.35)
            self.play(Create(tracks), FadeIn(climbers[0][1], climbers[1][1], tag), run_time=0.2 * t)
            stuck = climbers[0][0]
            self.play(stuck.animate(rate_func=wiggle).set_value(1.0), FadeIn(names[0]), run_time=0.33 * t)
            # Plain gradient ascent on the smooth curve.
            steps, a = [0.7], 0.7
            for _ in range(400):
                a = min(4.6, a + 0.03 * (slope(a + 1e-3) - slope(a - 1e-3)) / 2e-3)
                steps.append(a)
            go = ValueTracker(0)
            climbers[1][0].add_updater(lambda m: m.set_value(steps[int(go.get_value())]))
            self.add(climbers[1][0])
            self.play(go.animate(rate_func=linear).set_value(400), FadeIn(names[1]), run_time=0.38 * t)
            climbers[1][0].clear_updaters()

        with self.beat("cost") as t:
            self.clear_all(0.35)
            full = 12.6
            rows = [("judge", "10,000 steps", 0.01, YELLOW), ("model, with reward", "3,000 steps", 0.003, GREEN),
                    ("pre-training", "1,000,000+ steps", 1.0, ORANGE)]
            shares = [0.2, 0.16, 0.36]
            for (name, count, share, color), y, part in zip(rows, (2.5, 0.4, -1.7), shares):
                bar = Rectangle(width=full * share, height=0.8, stroke_width=0, fill_color=color, fill_opacity=0.9)
                bar.move_to([-full / 2, y - 0.75, 0], aligned_edge=LEFT)
                label = T(name, 42, color).move_to([-full / 2, y, 0], aligned_edge=LEFT)
                num = T(count, 42).move_to([full / 2, y, 0], aligned_edge=RIGHT)
                self.play(FadeIn(label, num), GrowFromEdge(bar, LEFT), run_time=part * t)
        self.clear_all()
