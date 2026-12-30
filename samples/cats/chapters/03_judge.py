from samples.cats.shared import *


def pour(cats, bar):
    """Copies of the cats stream into a bar as it grows."""
    drops = [c.copy() for c in cats]
    return (LaggedStart(*[d.animate(remover=True).move_to(bar).scale(0.3) for d in drops], lag_ratio=0.02),
            GrowFromEdge(bar, LEFT))


class Chapter(Narrated):
    def construct(self):
        real, model = herd("real", REAL_BAD), herd("model", MODEL_BAD)
        heads = VGroup(title("real"), title("model"))
        counts = VGroup(Count(ValueTracker(10), "real"), Count(ValueTracker(40), "model"))
        self.add(real, model, heads, counts, toy())

        with self.beat("sort"):
            self.until("tidy")
            self.play(*[LaggedStart(*[c.animate.move_to(place(k, side)) for c, k in zip(cats, cell_of(side))],
                                    lag_ratio=0.01) for cats, side in ((real, "real"), (model, "model"))], run_time=1.6)
            self.until("bottom")
            self.play(*[hop([c[i] for i in sorted(b)]) for c, b in ((real, REAL_BAD), (model, MODEL_BAD))], run_time=0.8)

        with self.beat("judge"):
            for c in counts:
                c[0].clear_updaters()
            self.play(FadeOut(counts), run_time=0.25)
            self.play(Transform(real, herd("real", REAL_BAD, SMALL, True)),
                      Transform(model, herd("model", MODEL_BAD, SMALL, True)),
                      heads[0].animate.scale(0.85).move_to([-5, 2.1, 0]),
                      heads[1].animate.scale(0.85).move_to([5, 2.1, 0]), run_time=0.8)
            self.until("judge")
            judge = judge_box().set_z_index(2)
            self.play(GrowFromCenter(judge), run_time=0.5)
            self.until("look at")
            flies = [c.copy() for pair in zip(real[3:40:9], model[5:42:9]) for c in pair]
            self.play(LaggedStart(*[f.animate.move_to(judge).scale(0.3) for f in flies], lag_ratio=0.3), run_time=1.8)
            self.remove(*flies)
            self.until("real photo")
            self.play(Indicate(heads[0], scale_factor=1.15, color=BLUE), run_time=0.5)
            self.until("model made")
            self.play(Indicate(heads[1], scale_factor=1.15, color=ORANGE), run_time=0.5)

        rows = []
        for beat, share, cues in (
                ("even", "60%", ("even cats", "ninety", "sixty", "perfect judge", "sixty percent")),
                ("crooked", "20%", ("crooked", "ten", "forty", "it says", "twenty"))):
            with self.beat(beat):
                face, blue, orange, na, nb = scales(beat)
                src = [c for i, c in enumerate(real) if (i in REAL_BAD) == (beat == "crooked")]
                src2 = [c for i, c in enumerate(model) if (i in MODEL_BAD) == (beat == "crooked")]
                self.until(cues[0])
                self.play(FadeIn(face, scale=0.5), run_time=0.4)
                self.until(cues[1])
                self.play(*pour(src, blue), FadeIn(na), run_time=0.8)
                self.until(cues[2])
                self.play(*pour(src2, orange), FadeIn(nb), run_time=0.8)
                self.until(cues[3])
                self.play(judge.animate(rate_func=there_and_back).scale(1.12), run_time=0.5)
                self.until(cues[4])
                says = T(f"judge says real: {share}", 38, YELLOW).move_to([-1.75, ROW[beat][0] - 0.8, 0], aligned_edge=LEFT)
                self.play(FadeIn(says, shift=DOWN * 0.3), run_time=0.45)
                rows.append(says)

        with self.beat("odds"):
            self.until("hiding")
            self.play(FadeOut(rows[0]), FadeOut(rows[1]), run_time=0.35)
            for kind, cue, answer in (("even", "ninety", "one and a half"), ("crooked", "ten", "a quarter")):
                eq = odds(kind)
                self.until(cue)
                self.play(FadeIn(eq[0], shift=DOWN * 0.2), run_time=0.45)
                self.until(answer)
                self.play(FadeIn(eq[1], scale=0.5), run_time=0.45)
