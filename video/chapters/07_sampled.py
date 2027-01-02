from video.shared import *

V, COLS, ROWS = 50304, 262, 192  # one dot per word, exactly
SWEEP = (20011 * np.arange(V)) % V  # the record's negative stride
RGB = {0: (30, 36, 46), 1: (88, 196, 221), 2: (131, 193, 103)}
rng = np.random.default_rng(5)
ZIPF = 1 / (np.arange(V) + 2.7) ** 1.05
ZIPF /= ZIPF.sum()
ORDER = rng.permutation(V)
GRAIN = rng.uniform(0.62, 1, (ROWS, COLS, 1)).repeat(4, 0).repeat(4, 1)  # lets single dots show


def candidates(P, step):
    """A simulated batch's answers (2), plus the record's rotating negatives (1) up to P words."""
    state = np.zeros(V, int)
    state[ORDER[np.random.default_rng(step).choice(V, 16384, p=ZIPF)]] = 2
    need = P - (state == 2).sum()
    idx = np.roll(SWEEP, -step * 17000)
    state[idx[state[idx] == 0][:need]] = 1
    return state


def picture(state):
    img = np.zeros((ROWS * 4, COLS * 4, 4), np.uint8)
    img[..., 3] = 255
    img[..., :3] = (13, 17, 23)
    colour = np.array([RGB[0], RGB[1], RGB[2]], np.uint8)[state].reshape(ROWS, COLS, 3)
    big = colour.repeat(4, 0).repeat(4, 1)
    img[..., :3] = big * GRAIN
    return img


class Chapter(Narrated):
    def construct(self):
        lanes = Lanes((88, 89, 90, 91))
        with self.beat("jump"):
            self.play(FadeIn(lanes), run_time=0.4)
            self.until("rebuilt")
            lanes.num[92].set_opacity(1)
            self.play(lanes.move(92, 0, 67.6, rate_func=linear), run_time=1.0)
            self.until("falls off")
            self.play(lanes.move(92, 67.6, 39.9, rate_func=rush_into), run_time=0.45)
            self.play(Flash(lanes.num[92], color=GREEN), lanes.reveal(92), run_time=0.5)
        self.clear_all(run_time=0.35)

        field = ImageMobject(picture(np.zeros(V, int)))
        field.set_resampling_algorithm(RESAMPLING_ALGORITHMS["nearest"])
        field.height = 6.6
        field.move_to([-2.35, 0, 0])

        def show(state):
            field.pixel_array = picture(state)
        x = 4.7
        count = lambda s, c=BLUE: T(s, 66, c).move_to([x, 0.9, 0])
        with self.beat("fifty"):
            self.play(FadeIn(field), FadeIn(T("each dot is one word", 34, DIM).move_to([x, 3.0, 0])), run_time=0.4)
            sub = T("words scored", 38, DIM).move_to([x, 0.1, 0])
            self.until("every single")
            self.play(FadeIn(sub, shift=UP * 0.2), run_time=0.4)
            self.until("scores all")

            def light(_, a):
                s = np.zeros(V, int)
                s[:int(a * V)] = 1
                show(s)
            self.play(UpdateFromAlphaFunc(field, light, rate_func=linear), run_time=1.2)
            n = count("50,304")
            self.play(FadeIn(n, scale=0.8), run_time=0.4)
            self.until("just to learn")
            self.play(Indicate(n, scale_factor=1.12, color=BLUE), run_time=0.5)
            self.until("one of them")
            k = 88 * COLS + 150
            s = np.ones(V, int)
            s[k] = 2
            show(s)
            spot = field.get_corner(UL) + np.array([(150.5 / COLS) * field.width, -(88.5 / ROWS) * field.height, 0])
            ring = Circle(radius=0.3, color=GREEN, stroke_width=8).move_to(spot)
            self.play(Create(ring), run_time=0.4)
            word = tile("playground", GREEN, 38).next_to(ring, DOWN, buff=0.2)
            self.play(FadeIn(word), run_time=0.3)

        with self.beat("sample"):
            self.play(FadeOut(ring), FadeOut(word), run_time=0.3)
            self.until("overkill")
            self.play(FadeOut(n), run_time=0.2)
            show(candidates(10240, 0))
            n = count("10,240")
            self.play(FadeIn(n, scale=1.3), run_time=0.4)
            self.until("every answer")
            self.play(FadeIn(T("answers in the batch", 34, GREEN).move_to([x, -1.2, 0])), run_time=0.4)
            self.until("rotating")
            self.play(FadeIn(T("wrong ones, rotating", 34, BLUE).move_to([x, -1.9, 0])), FadeIn(T("simulated batch", 26, DIM).move_to([x, -3.3, 0])), run_time=0.3)
            for step in range(1, 7):
                show(candidates(10240, step))
                self.play(n.animate(rate_func=there_and_back).scale(1.06), run_time=0.35)

        with self.beat("cheating"):
            self.until("bend")
            for step in range(7, 10):
                show(candidates(10240, step))
                self.play(n.animate(rate_func=there_and_back).scale(1.06), run_time=0.4)
            for cue, P, text in (("sample grows", 14336, "14,336"), (None, 24576, "24,576"), ("every word", V, "50,304")):
                if cue:
                    self.until(cue)
                show(candidates(P, 20 + P % 7) if P < V else np.ones(V, int))
                self.play(FadeOut(n), run_time=0.15)
                n = count(text, ORANGE if P < V else GREEN)
                self.play(FadeIn(n, scale=1.3), run_time=0.35)
            self.until("final test")
            self.play(Create(SurroundingRectangle(field, color=GREEN, buff=0.1, stroke_width=6)), run_time=0.7)
        self.clear_all(run_time=0.35)
