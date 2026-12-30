from kit.stage import *
from video.shared import *


class Chapter(Narrated):
    def race(self, t, title, sub, start, end, digits, y, delay):
        """A bar at true scale shrinking from the base model's distance to the corrected one's."""
        full, v = 9.6, ValueTracker(start)
        left = -6.3
        name = T(title, 44).move_to([left, y + 1.3, 0], aligned_edge=LEFT)
        note = T(sub, 32, DIM).next_to(name, RIGHT, buff=0.4).align_to(name, DOWN)
        ghost = Rectangle(width=full, height=1.1, stroke_color=ORANGE, stroke_width=3, fill_opacity=0).move_to(
            [left, y, 0], aligned_edge=LEFT)
        mix = lambda: interpolate_color(ManimColor(GREEN), ManimColor(ORANGE), (v.get_value() - end) / (start - end))
        bar = always_redraw(lambda: Rectangle(width=full * v.get_value() / start, height=1.1, stroke_width=0,
                                              fill_color=mix(), fill_opacity=0.9).move_to([left, y, 0], aligned_edge=LEFT))
        num = always_redraw(lambda: T(f"{v.get_value():.{digits}f}", 62, mix()).move_to([left + full + 0.35, y, 0], aligned_edge=LEFT))
        grow = Rectangle(width=full, height=1.1, stroke_width=0, fill_color=ORANGE, fill_opacity=0.9).move_to(ghost)
        self.play(FadeIn(name, note), run_time=0.5)
        self.play(GrowFromEdge(grow, LEFT), run_time=delay * t - 1.0)
        self.add(ghost, bar)
        self.remove(grow)
        self.play(FadeIn(num), run_time=0.5)
        self.play(v.animate.set_value(end), run_time=(0.93 - delay) * t)
        return VGroup(name, note, ghost, bar, num)

    def construct(self):
        with self.beat("fid") as t:
            self.race(t, "FID", "SiT, no guidance; lower is better", 9.38, 2.62, 2, 1.3, 0.52)
        with self.beat("other") as t:
            self.race(t, "Distance seen by DINOv3", "the judge used DINOv2", 88.2, 19.3, 1, -1.9, 0.5)

        with self.beat("taste") as t:
            self.clear_all(0.35)
            head = T("human-taste scores, never used in training", 42, DIM).move_to([0, 2.7, 0])
            names = ["ImageReward", "PickScore", "Aesthetics", "HPSv2"]
            self.play(FadeIn(head), run_time=0.3)
            groups = []
            for i, n in enumerate(names):
                c = card(T(n, 38), YELLOW, width=2.95, height=1.1).move_to([(i - 1.5) * 3.25, -1.7, 0])
                arrow = Arrow([(i - 1.5) * 3.25, -0.9, 0], [(i - 1.5) * 3.25, 1.7, 0], buff=0, color=GREEN,
                              stroke_width=14, max_tip_length_to_length_ratio=0.25)
                groups.append((c, arrow))
            self.play(LaggedStart(*[FadeIn(c, shift=UP * 0.3) for c, _ in groups], lag_ratio=0.2), run_time=0.27 * t)
            self.play(LaggedStart(*[GrowArrow(a) for _, a in groups], lag_ratio=0.3), run_time=0.45 * t)
            note = T("up means better; heights not to scale", 28, DIM).move_to([0, -3.1, 0])
            self.play(FadeIn(note), run_time=0.3)

        with self.beat("copy") as t:
            self.clear_all(0.35)
            seen = ValueTracker(0)
            axes = Axes(x_range=[0, 1, 2], y_range=[0, 1.1, 2], x_length=9.8, y_length=4.6,
                        axis_config={"color": DIM, "include_tip": False, "stroke_width": 3}).move_to([-1.4, 0.05, 0])
            fn = lambda a: 0.42 + 0.58 * np.exp(-9 * a)
            goal = DashedLine(axes.c2p(0, 0.2), axes.c2p(1, 0.2), color=GREEN, stroke_width=6)
            goal_name = T("improved\\ model", 36, GREEN).next_to(goal, RIGHT, buff=0.25)
            ylab = T("distance to real", 36, DIM).next_to(axes, UP, buff=0.12).align_to(axes, LEFT)
            xlab = T("copied pictures seen", 36, DIM).next_to(axes, DOWN, buff=0.2)
            many = T("50 million+", 36).next_to(axes.c2p(1, 0), DOWN, buff=0.25)

            def make():
                xs = np.linspace(0, max(seen.get_value(), 0.004), 120)
                line = VMobject(stroke_color=ORANGE, stroke_width=7)
                line.set_points_as_corners([axes.c2p(a, fn(a)) for a in xs])
                return VGroup(line, Dot(line.get_end(), radius=0.14, color=ORANGE))

            student = always_redraw(make)
            tag = T("schematic curve", 28, DIM).to_corner(UR, buff=0.35)
            self.play(FadeIn(axes, goal, goal_name, ylab, xlab, tag, student), run_time=0.4)
            self.play(seen.animate.set_value(1), run_time=0.66 * t, rate_func=linear)
            stu = T("copying\\ student", 36, ORANGE).next_to(axes.c2p(1, fn(1)), RIGHT, buff=0.25).shift(UP * 0.3)
            self.play(FadeIn(stu, many), run_time=0.4)
            gap = DoubleArrow(axes.c2p(0.93, 0.2), axes.c2p(0.93, fn(1)), buff=0.05, color=RED, stroke_width=5)
            self.play(GrowFromCenter(gap), run_time=0.4)

        with self.beat("limits") as t:
            self.clear_all(0.35)
            xs = [-4.8, -1.6, 1.6, 4.8]
            offs = [1.2, -1.3, 0.0, 1.1]

            def make(i, off):
                face = cat(off, 1.12, ORANGE).move_to([xs[i], 0.5, 0])
                if i == 2:  # a flaw the lens cannot see: an extra spot
                    face.add(*[Dot(face.get_center() + np.array(p), radius=0.1, color=RED)
                               for p in ([-0.62, -0.35, 0], [0.1, 0.65, 0], [0.7, -0.3, 0])])
                return face

            faces = [make(i, o) for i, o in enumerate(offs)]
            lens = Circle(radius=1.65, color=YELLOW, stroke_width=7).move_to([-5.0, 0.5, 0])
            self.play(FadeIn(*faces), run_time=0.4)
            self.play(FadeIn(lens), run_time=0.3)
            step = 0.1 * t
            for i in range(4):
                self.play(lens.animate.move_to([xs[i], 0.5, 0]), run_time=step)
                if i != 2:
                    self.play(Transform(faces[i], cat(0, 1.12, GREEN).move_to([xs[i], 0.5, 0])), run_time=0.5 * step)
                else:
                    miss = T("invisible to the judge", 38, RED).move_to([1.6, -1.75, 0])
                    self.play(FadeIn(miss), run_time=0.5 * step)
            guide = T("also: smaller gains when guidance is already on", 40, DIM).move_to([0, -3.0, 0])
            self.play(FadeOut(lens), FadeIn(guide, shift=UP * 0.2), run_time=0.09 * t)
            self.play(Indicate(guide, color=FG, scale_factor=1.04), run_time=0.15 * t)
        self.clear_all()
