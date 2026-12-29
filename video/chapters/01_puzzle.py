from kit.stage import *
from video.shared import *

class Chapter(Narrated):
    def construct(self):
        header=title("Why is realism still missing?")
        real=cloud(DATA,GREEN,RIGHT*2)
        generated=cloud(MODEL,ORANGE,LEFT*0.2)
        indicator=ValueTracker(0)
        arrow=Arrow(LEFT*4,RIGHT*4,color=BLUE)
        with self.beat("puzzle") as t:
            self.play(FadeIn(header),FadeIn(real),FadeIn(generated),run_time=safe_run(t))
        with self.beat("question") as t:
            self.play(generated.animate.shift(RIGHT*0.4),run_time=safe_run(t))
        with self.beat("proxy") as t:
            self.play(FadeIn(field()),run_time=safe_run(t))
        with self.beat("gap") as t:
            self.play(generated.animate.shift(RIGHT*0.5+UP*0.2),run_time=safe_run(t))
        with self.beat("turn") as t:
            self.play(Indicate(real, color=GREEN,scale_factor=1.12),run_time=safe_run(t))
        self.clear_all()
