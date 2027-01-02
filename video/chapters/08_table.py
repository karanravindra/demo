from video.shared import *

ROWS = 84_602_880
BI, TRI = 15_005_970, 77_105_368  # the record's hash of "to the" and "ran to the", with real token ids
TOP, H, TX = 3.2, 6.4, 5.0
rng = np.random.default_rng(2)


def strip(seed):
    c = np.random.default_rng(seed).uniform(0.25, 1, 9)
    return VGroup(*[Square(0.3, stroke_width=0, fill_color=interpolate_color(ManimColor(PANEL), ManimColor(PURPLE), float(v)), fill_opacity=1) for v in c]).arrange(RIGHT, buff=0.03)


class Chapter(Narrated):
    def construct(self):
        words = VGroup(*[tile(w, BLUE, 46) for w in ("ran", "to", "the")]).arrange(RIGHT, buff=0.2).move_to([-5.0, 1.9, 0])
        box = card("scramble", ORANGE, width=2.9, height=1.2, size=42).move_to([-0.6, 1.9, 0])
        table = Rectangle(width=2.9, height=H, color=PURPLE, stroke_width=4, fill_color=PANEL, fill_opacity=1).move_to([TX, TOP - H / 2, 0])
        lines = VGroup(*[Line([TX - 1.45, TOP - H * k / 40, 0], [TX + 1.45, TOP - H * k / 40, 0], color=PURPLE, stroke_width=1, stroke_opacity=0.4) for k in range(1, 40) if k not in (13, 14, 26, 27)])
        model = card("the model", BLUE, width=4.6, height=1.3, size=46).move_to([-3.6, -2.5, 0])
        halves = VGroup(T("pairs", 34, PURPLE).move_to([TX, 1.04, 0]), T("triples", 34, PURPLE).move_to([TX, -1.04, 0]),
                        Line([TX - 1.45, 0, 0], [TX + 1.45, 0, 0], color=PURPLE, stroke_width=4))

        def fetch(use, row, seed, cues):
            """Words into the hash, a row number out, that row's strip back to the model."""
            a, b, c = cues
            self.until(a)
            ghosts = VGroup(*[w.copy() for w in use])
            self.play(ghosts.animate.move_to(box).set_opacity(0), *[glow(w, ORANGE) for w in use], run_time=0.6)
            self.remove(ghosts)
            self.until(b)
            num = Integer(0, mob_class=Text, font_size=40, color=ORANGE).move_to([-0.6, 0.7, 0])

            def spin(m, t):
                m.set_value(int(rng.integers(1e7, 8e7)) if t < 0.95 else row).move_to([-0.6, 0.7, 0])
            self.play(UpdateFromAlphaFunc(num, spin), run_time=0.7)
            y = TOP - H * row / ROWS
            lit = Rectangle(width=2.9, height=0.16, stroke_width=0, fill_color=PURPLE, fill_opacity=1).move_to([TX, y, 0])
            arrow = Line([1.2, 0.7, 0], [TX - 1.5, y, 0], color=ORANGE, stroke_width=4)
            self.play(Create(arrow), run_time=0.3)
            self.play(FadeIn(lit), run_time=0.2)
            self.until(c)
            s = strip(seed).move_to(lit)
            self.play(s.animate.move_to([-3.6 + (1.7 if seed % 2 else -1.7), -1.35, 0]), run_time=0.7)
            return num, arrow, lit, s

        with self.beat("lookup"):
            self.play(FadeIn(words), FadeIn(table), FadeIn(lines), FadeIn(halves), run_time=0.4)
            self.play(FadeIn(model), run_time=0.3)
            self.until("Take")
            self.play(FadeIn(box, scale=0.8), run_time=0.35)
            num, arrow, lit, s1 = fetch(words[1:], BI, 2, ("last two", "row number", "fetch"))
        with self.beat("three"):
            self.play(FadeOut(num), FadeOut(arrow), lit.animate.set_opacity(0.35), run_time=0.3)
            num, arrow, lit2, s2 = fetch(words, TRI, 3, ("last three", "common", "own entry"))
            self.until("from scratch")
            self.play(s1.animate.move_to(model).scale(0.3).set_opacity(0), s2.animate.move_to(model).scale(0.3).set_opacity(0),
                      glow(model, PURPLE), run_time=0.7)
        self.clear_all(run_time=0.35)

        side = 6.4
        small = side * (377_280 / ROWS) ** 0.5
        sq = Square(small, stroke_width=0, fill_color=PURPLE, fill_opacity=0.9).move_to([-6.3, -3.2, 0], aligned_edge=DL)
        corner = sq.get_corner(DL)
        with self.beat("size"):
            self.play(GrowFromCenter(sq), run_time=0.4)
            self.until("377")
            old = T("377,280 rows", 46, PURPLE).move_to([-3.6, -2.95, 0])
            self.play(FadeIn(old, shift=RIGHT * 0.2), run_time=0.4)
            self.until("This one")
            self.play(FadeOut(old), run_time=0.2)
            self.play(sq.animate(rate_func=rush_from).become(Square(side, stroke_width=0, fill_color=PURPLE, fill_opacity=0.9).move_to(corner, aligned_edge=DL)), run_time=1.1)
            new = VGroup(T("84,602,880", 60, PURPLE), T("rows", 42, DIM)).arrange(DOWN, buff=0.2).move_to([3.7, 1.6, 0])
            self.play(FadeIn(new, shift=LEFT * 0.3), run_time=0.4)

        total = ValueTracker(0)
        with self.beat("params"):
            self.play(FadeIn(note("areas to scale; flashing rows are schematic")), run_time=0.3)
            self.until("how big")
            self.play(Indicate(sq, scale_factor=1.02, color=PURPLE), run_time=0.6)
            self.until("the transformer")
            speck = Square(side * (0.124 / 65) ** 0.5, stroke_width=0, fill_color=BLUE, fill_opacity=1).move_to([1.2, -3.06, 0])
            self.play(FadeOut(new), run_time=0.2)
            self.play(FadeIn(speck, scale=3), FadeIn(T("the transformer", 40, BLUE).next_to(speck, RIGHT, buff=0.3)), run_time=0.5)
            self.until("the small GPT-2")
            self.play(Indicate(speck, scale_factor=1.25, color=BLUE), run_time=0.6)
            self.until("with the table")
            big = always_redraw(lambda: DecimalNumber(total.get_value(), num_decimal_places=0, mob_class=Text, font_size=110, color=PURPLE).move_to([3.7, 1.5, 0]))
            self.add(big)
            self.play(total.animate(rate_func=rush_from).set_value(65), run_time=1.1)
            unit = T("billion parameters", 44, DIM).move_to([3.7, 0.3, 0])
            self.play(FadeIn(unit), run_time=0.3)

        with self.beat("sparse"):
            self.play(sq.animate.set_fill(PURPLE, 0.35), run_time=0.5)
            c, last = sq.get_center(), None
            self.until("because")
            for k in range(7):
                pts = rng.uniform(-side / 2 + 0.1, side / 2 - 0.1, (60, 2))
                lit = VGroup(*[Square(0.07, stroke_width=0, fill_color=FG, fill_opacity=1).move_to(c + [a, b, 0]) for a, b in pts])
                self.play(FadeIn(lit), *([FadeOut(last)] if last else []), run_time=0.55)
                last = lit
        big.clear_updaters()
        self.clear_all(run_time=0.35)
