from video.shared import *

# After " play". The red ones come from the record's own canonical_mask.py; the others are ordinary words it allows.
BAD = ["ground", "ing", "er", "ed", "s", "able", "ful", "back", "book", "off", "set", "side", "ers", "son", "sh", "sc"]
OK = ["with", "in", "outside", "the", "a", "on", "music", "and", "tag", "at", "for", "chess", "nice", "again", "it", "by",
      "football", "games", "cards", "until", "all", "after", "every", "around", "together", "fair", "under", "near", "here", "too", "well", "now"]


class Chapter(Narrated):
    def construct(self):
        play = tile("play", BLUE, 96, 0.4).move_to([-2.9, 0.3, 0])
        ground = tile("ground", ORANGE, 96, 0.4).move_to([3.6, 0.3, 0])
        with self.beat("ground"):
            stages = VGroup(card("training", BLUE, width=7.5, height=1.6, size=56), card("final test", ORANGE, width=3.6, height=1.6, size=56)).arrange(RIGHT, buff=0.3)
            self.play(FadeIn(stages, shift=RIGHT * 0.3), run_time=0.4)
            self.until("never touches")
            self.play(*dim(stages[0]), glow(stages[1], ORANGE), run_time=0.7)
            self.until("Say")
            self.play(FadeOut(stages), run_time=0.35)
            self.until("the text so far")
            self.play(FadeIn(play, shift=RIGHT * 0.5), run_time=0.5)
            self.until("Could")
            self.play(FadeIn(ground, shift=LEFT * 0.5), run_time=0.5)
            self.until("ground")
            self.play(ground.animate(rate_func=there_and_back).shift(LEFT * 1.1), run_time=1.0)

        with self.beat("never"):
            self.until("because")
            one = tile("playground", GREEN, 96, 0.4).move_to([0, 0.3, 0])
            self.play(play.animate.next_to(ORIGIN, LEFT, buff=0).set_y(0.3), ground.animate.next_to(ORIGIN, RIGHT, buff=0).set_y(0.3), run_time=0.7)
            self.until("one single")
            self.play(FadeOut(play), FadeOut(ground), run_time=0.15)
            self.play(FadeIn(one, scale=1.1), run_time=0.35)
            self.until("so play")
            pair = VGroup(tile("play", BLUE, 56), tile("ground", ORANGE, 56)).arrange(RIGHT, buff=0.3).move_to([0, -2.1, 0])
            self.play(FadeIn(pair, shift=UP * 0.3), run_time=0.4)
            self.until("never")
            self.play(Create(Cross(pair, stroke_color=RED, stroke_width=9)), run_time=0.5)
        self.clear_all(run_time=0.35)

        rng = np.random.default_rng(3)
        slots = rng.permutation(48)
        labels = [None] * 48
        for s, w in zip(slots, BAD + OK):
            labels[s] = w
        wall = VGroup(*[seat(T(w, 36, FG), w, 36, [-5.9 + 1.69 * (i % 8), 1.9 - 0.85 * (i // 8), 0]) for i, w in enumerate(labels)])
        reds = [wall[s] for s in sorted(slots[:16])]
        with self.beat("waste"):
            head = tile("play", BLUE, 44).move_to([-4.6, 3.3, 0])
            self.play(FadeIn(head), LaggedStart(*[FadeIn(w) for w in wall], lag_ratio=0.02), run_time=0.7)
            self.until("there are")
            self.play(glow(head, BLUE), run_time=0.5)
            self.until("397")
            self.play(LaggedStart(*[w.animate.set_color(RED) for w in reds], lag_ratio=0.08),
                      FadeIn(T("397 of 50,257 tokens can't follow", 40, RED).move_to([1.2, 3.3, 0])), run_time=1.0)
            self.until("still wastes")
            self.play(LaggedStart(*[Indicate(w, scale_factor=1.15, color=RED) for w in reds], lag_ratio=0.05), run_time=1.0)
        self.clear_all(run_time=0.35)

        p = np.array([0.34, 0.25, 0.15, 0.15, 0.11])
        q = np.array([p[0], p[1], p[2], 0, 0]) / p[:3].sum()
        bars = Bars(p, ["with", "in", "outside", "ing", "ground"], [BLUE] * 3 + [RED] * 2, unit=10, width=1.6, gap=0.7).place(0, -2.4)
        with self.beat("mask"):
            self.play(FadeIn(bars), FadeIn(note()), FadeIn(T("after “play”", 40, DIM).move_to([0, 3.4, 0])), run_time=0.4)
            self.until("crosses")
            marks = VGroup(*[Line(bars.names[i].get_left() + LEFT * 0.12, bars.names[i].get_right() + RIGHT * 0.12, color=RED, stroke_width=5) for i in (3, 4)])
            self.play(Create(marks), run_time=0.5)
            self.until("hands")
            chunks = []
            for i in (3, 4):
                for j in range(3):
                    chunks.append(Square(0.32, stroke_width=0, fill_color=RED, fill_opacity=1).move_to(bars.bars[i]).shift(UP * 0.3 * (j - 1)))
            self.play(LaggedStart(*[c.animate.move_to(bars.bars[k % 3].get_top()).set_color(BLUE) for k, c in enumerate(chunks)], lag_ratio=0.1),
                      *bars.to(q), run_time=1.3)
            self.play(*[FadeOut(c) for c in chunks], run_time=0.2)
            self.until("come next")
            self.play(LaggedStart(*[Indicate(bars.names[i], scale_factor=1.2, color=GREEN) for i in range(3)], lag_ratio=0.3), run_time=0.8)
        self.clear_all(run_time=0.35)

        with self.beat("time91"):
            y = lambda l: (l - 3.28) * 900
            line = DashedLine([-6, 0.3, 0], [6, 0.3, 0], color=GREEN, stroke_width=4)
            dot = Dot([0, 0.3 + y(3.2770) / 2, 0], radius=0.2, color=BLUE)
            tag = T("target 3.28", 38, GREEN).move_to([-4.6, 0.8, 0])
            num = T("loss 3.2770", 44, BLUE).next_to(dot, RIGHT, buff=0.4)
            self.play(Create(line), FadeIn(tag), FadeIn(dot), FadeIn(num), run_time=0.5)
            self.until("fairer")
            new = dot.copy().move_to([0, 0.3 + y(3.2753) / 2, 0])
            self.play(FadeOut(num), run_time=0.15)
            self.play(Transform(dot, new), run_time=0.5)
            self.play(FadeIn(T("loss 3.2753", 44, ORANGE).next_to(new, RIGHT, buff=0.4)), run_time=0.3)
            self.until("score improves")
            finish(self, 91, (88, 89, 90), "stop training", gain="−0.4")
        self.clear_all(run_time=0.35)
