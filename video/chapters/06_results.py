from kit.stage import *
from video.shared import *

class Chapter(Narrated):
    def construct(self):
        header=title("What changed?")
        lbl=T("SiT guidance-free FID  |  lower is better",32)
        lbl.move_to(UP*2.3)
        bar1=Rectangle(width=6.3,height=0.55,fill_color=ORANGE,fill_opacity=1,stroke_width=0).move_to(UP*0.8)
        bar2=Rectangle(width=6.3,height=0.55,fill_color=GREEN,fill_opacity=1,stroke_width=0).move_to(DOWN*0.4)
        n1=T("9.38  base",36,ORANGE).next_to(bar1,LEFT,buff=0.25)
        n2=T("2.62  DRL",36,GREEN).next_to(bar2,LEFT,buff=0.25)
        with self.beat("fid") as t:
            self.play(FadeIn(header),FadeIn(lbl),FadeIn(bar1),FadeIn(bar2),FadeIn(n1),FadeIn(n2),run_time=0.8)
            self.play(bar2.animate.stretch_to_fit_width(1.76).align_to(bar1,LEFT),run_time=safe_run(t,0.65))
        with self.beat("semantic") as t:
            title2=T("DINOv3 semantic FD: 88.2 to 19.3",38,BLUE).move_to(DOWN*2)
            self.play(FadeIn(title2),run_time=safe_run(t))
        with self.beat("backbones") as t:
            self.play(Indicate(bar2,scale_factor=1.08,color=GREEN),run_time=safe_run(t))
        with self.beat("limits") as t:
            self.play(bar1.animate.fade(0.35),run_time=safe_run(t))
        with self.beat("finish") as t:
            self.play(Indicate(bar2,scale_factor=1.14,color=GREEN),run_time=safe_run(t))
        self.clear_all()
