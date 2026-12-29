from kit.stage import *
from video.shared import *

class Chapter(Narrated):
    def construct(self):
        header=title("A classifier becomes a reward")
        ax=Axes(x_range=[-4,4,2],y_range=[-3,3,1.5],x_length=8,y_length=4,axis_config={"color":DIM,"include_tip":False})
        curve=ax.plot(lambda x:x,color=YELLOW)
        moving=ValueTracker(-2)
        dot=always_redraw(lambda:Dot(ax.c2p(moving.get_value(),moving.get_value()),color=ORANGE,radius=0.13))
        eq=M('r(x) approx log (q(x) / p_"base"(x))',48)
        group=VGroup(ax,curve,dot).shift(DOWN*0.3)
        with self.beat("logit") as t:
            self.play(FadeIn(header),Create(ax),Create(curve),FadeIn(dot),run_time=1.0)
            self.play(moving.animate.set_value(2),run_time=safe_run(t,0.65))
        with self.beat("ratio") as t:
            self.play(FadeOut(group),Write(eq),run_time=safe_run(t))
        with self.beat("target") as t:
            self.play(eq.animate.set_color(GREEN).scale(1.07),run_time=safe_run(t))
        with self.beat("caveat") as t:
            note=T("Only what the frozen encoder sees",34,ORANGE).next_to(eq,DOWN,buff=0.8)
            self.play(FadeIn(note),run_time=safe_run(t))
        with self.beat("important") as t:
            self.play(Indicate(eq,scale_factor=1.1,color=GREEN),run_time=safe_run(t))
        self.clear_all()
