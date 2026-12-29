from kit.stage import *
from video.shared import *

class Chapter(Narrated):
    def construct(self):
        header=title("Learn the reward from data")
        real=cloud(DATA,GREEN)
        samples=cloud(MODEL,ORANGE)
        boundary=Line(LEFT*1.7+UP*3,RIGHT*1.7+DOWN*3,color=PURPLE,stroke_width=6)
        score=Rectangle(width=0.2,height=0.4,color=YELLOW,fill_color=YELLOW,fill_opacity=1).shift(RIGHT*4+DOWN)
        with self.beat("two") as t:
            self.play(FadeIn(header),FadeIn(real),FadeIn(samples),run_time=safe_run(t))
        with self.beat("features") as t:
            self.play(real.animate.shift(LEFT*0.3),samples.animate.shift(RIGHT*0.3),run_time=safe_run(t))
        with self.beat("classifier") as t:
            self.play(Create(boundary),run_time=safe_run(t))
        with self.beat("guess") as t:
            self.play(samples[0].animate.move_to(LEFT*0.1+UP*0.6),run_time=safe_run(t))
        with self.beat("signal") as t:
            self.play(samples[1].animate.shift(RIGHT*1.2+UP*1.6),boundary.animate.set_color(GREEN),run_time=safe_run(t))
        self.clear_all()
