from kit.stage import *
from video.shared import *

class Chapter(Narrated):
    def construct(self):
        header=title("Reward + a stay-close penalty")
        data=cloud(DATA,GREEN,RIGHT*0.7)
        base=cloud(MODEL,ORANGE,LEFT*0.6)
        weight=ValueTracker(0)
        tether=DashedLine(LEFT*2+DOWN*1.3,RIGHT*1+UP*1,color=PURPLE)
        with self.beat("fine") as t:
            self.play(FadeIn(header),FadeIn(data),FadeIn(base),run_time=safe_run(t))
        with self.beat("knob") as t:
            self.play(Create(tether),base.animate.shift(RIGHT*0.8+UP*0.6),run_time=safe_run(t))
        with self.beat("balance") as t:
            self.play(base.animate.shift(RIGHT*1.1+UP*0.85),run_time=safe_run(t))
        with self.beat("ask") as t:
            self.play(Indicate(data,scale_factor=1.14,color=YELLOW),run_time=safe_run(t))
        with self.beat("stage") as t:
            self.play(base.animate.shift(RIGHT*0.5+UP*0.25),tether.animate.fade(0.75),run_time=safe_run(t))
        self.clear_all()
