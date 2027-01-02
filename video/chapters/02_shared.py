from video.shared import *

NAMES = ["attention", "MLP"] * 3
TRICKS = [("QK-norm", -5.0, 2.2), ("ReLU²", 5.0, 2.2), ("sliding windows", -5.0, 1.1), ("value embeddings", 5.0, 1.1),
          ("bigram table", -5.0, 0.0), ("gated skips", 5.0, 0.0), ("multi-token loss", -5.0, -1.1), ("Muon", 5.0, -1.1)]
MIX = np.array([[.9, .2, .4], [.2, .9, .3], [.5, .3, 1.], [.1, .6, .2], [1., .8, .6]])  # illustrative


class Chapter(Narrated):
    def construct(self):
        words = sentence(-3.3)
        blocks = VGroup(*[card(n, BLUE, width=4.0, height=0.62, size=32, pad=0.1) for n in NAMES]).arrange(UP, buff=0.18).move_to([0, 0, 0])
        guess = tile("playground", GREEN, 42).move_to([0, 3.15, 0])

        with self.beat("familiar"):
            self.play(LaggedStart(*[FadeIn(w, shift=UP * 0.4) for w in words], lag_ratio=0.2), run_time=0.9)
            self.until("words go in")
            self.play(LaggedStart(*[glow(w, BLUE) for w in words], lag_ratio=0.3), run_time=0.9)
            self.until("blocks")
            self.play(LaggedStart(*[FadeIn(b, shift=UP * 0.3) for b in blocks], lag_ratio=0.15), run_time=0.9)
            self.until("refine")
            self.play(LaggedStart(*[glow(b, BLUE) for b in blocks], lag_ratio=0.35), run_time=1.6)
            self.until("a guess")
            self.play(GrowFromCenter(guess), run_time=0.5)

        chips = VGroup(*[tile(t, ORANGE, 32).move_to([x, y, 0]) for t, x, y in TRICKS])
        with self.beat("more"):
            self.until("stops there")
            self.play(blocks.animate(rate_func=there_and_back).scale(0.96), run_time=0.5)
            self.until("because")
            self.play(LaggedStart(*[FadeIn(c, shift=(RIGHT if c.get_x() < 0 else LEFT) * 1.2) for c in chips], lag_ratio=0.3), run_time=2.6)

        with self.beat("again"):
            self.play(FadeOut(chips), run_time=0.4)
            self.until("once")
            first = Arrow([0, -2.9, 0], blocks[0].get_bottom(), color=BLUE, buff=0.02, stroke_width=7, max_tip_length_to_length_ratio=0.4)
            self.play(GrowArrow(first), run_time=0.4)
            self.until("again")
            rail = VMobject(color=ORANGE, stroke_width=6).set_points_as_corners(
                [words.get_left(), [-4.2, words.get_y(), 0], [-4.2, blocks[5].get_y(), 0]])
            self.play(Create(rail), run_time=0.6)
            ins = VGroup(*[Arrow([-4.2, blocks[i].get_y(), 0], blocks[i].get_left(), color=ORANGE, buff=0.03, stroke_width=6) for i in (1, 2, 3, 4, 5)])
            self.play(LaggedStart(*[GrowArrow(a) for a in ins], lag_ratio=0.3), run_time=1.3)
            self.until("never lose")
            self.play(LaggedStart(*[glow(b, ORANGE, opacity=0.7) for b in blocks], lag_ratio=0.2), run_time=1.0)

        with self.beat("skips"):
            pairs = [(0, 3), (1, 5), (3, 5)]
            amount = [ValueTracker(0.5) for _ in pairs]

            def arc(k):
                i, j = pairs[k]
                a, b = blocks[i].get_right(), blocks[j].get_right()
                return ArcBetweenPoints(a + UP * 0.08, b + DOWN * 0.08, angle=PI * 0.85, color=ORANGE, stroke_width=2 + 16 * amount[k].get_value())
            arcs = [always_redraw(lambda k=k: arc(k)) for k in range(3)]
            self.until("jump over")
            self.play(LaggedStart(*[Create(arc(k)) for k in range(3)], lag_ratio=0.3), run_time=0.9)
            for m in list(self.mobjects):
                if isinstance(m, ArcBetweenPoints):
                    self.remove(m)
            self.add(*arcs)
            self.until("tiny network")
            net = card("mixer", ORANGE, size=34).move_to([5.4, -1.9, 0])
            self.play(FadeIn(net, scale=0.7), FadeIn(note()), run_time=0.4)
            self.until("word by word")
            for w, mix in zip(words, MIX):
                self.play(glow(w, ORANGE), *[a.animate.set_value(v) for a, v in zip(amount, mix)], run_time=0.55)
        self.clear_all(run_time=0.35)

        n = 20
        turn = np.array([[np.cos(.5), -np.sin(.5)], [np.sin(.5), np.cos(.5)]])
        s = ValueTracker(0)

        def arrows():
            a = s.get_value()
            shape = turn @ np.diag([5.2 * (1 - a) + 2.3 * a, 0.7 * (1 - a) + 2.3 * a])
            out = VGroup()
            for k in range(n):
                p = shape @ [np.cos(TAU * k / n), np.sin(TAU * k / n)]
                out.add(Line(ORIGIN, [p[0], p[1], 0], color=ORANGE, stroke_width=5), Dot([p[0], p[1], 0], radius=0.09, color=ORANGE))
            return out.shift(DOWN * 0.3)
        with self.beat("muon"):
            fan = always_redraw(arrows)
            self.play(FadeIn(arrows()), FadeIn(note("schematic")), run_time=0.4)
            self.remove(self.mobjects[-2])
            self.clear()
            self.add(fan, note("schematic"))
            self.until("Muon")
            label = T("one update, seen as directions", 40, DIM).move_to([0, 3.4, 0])
            self.play(FadeIn(label), run_time=0.4)
            self.until("evens out")
            self.play(s.animate.set_value(1), run_time=1.3)
            self.until("no single")
            self.play(s.animate(rate_func=there_and_back).set_value(0.6), run_time=0.9)
        self.clear_all(run_time=0.35)
