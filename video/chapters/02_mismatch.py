from kit.stage import *
from video.shared import *

class Chapter(Narrated):
    def construct(self):
        header=title("Local loss, global picture")
        arrows=field()
        dot=Dot(LEFT*4+DOWN*1.8,color=ORANGE,radius=0.18)
        target=Circle(radius=0.85,color=GREEN).shift(RIGHT*3+UP*1.4)
        path=VMobject(color=ORANGE,stroke_width=5)
        path.set_points_smoothly([LEFT*4+DOWN*1.8,LEFT*2+DOWN*0.7,ORIGIN,RIGHT*2,RIGHT*3+DOWN*0.2])
        with self.beat("training") as t:
            self.play(FadeIn(header),FadeIn(arrows),FadeIn(dot),run_time=0.5)
            self.play(MoveAlongPath(dot,path),run_time=safe_run(t,0.75))
        with self.beat("local") as t:
            self.play(arrows.animate.set_color(BLUE),run_time=safe_run(t))
        with self.beat("global") as t:
            self.play(Create(target),dot.animate.move_to(RIGHT*3+DOWN*0.2),run_time=safe_run(t))
        with self.beat("ask") as t:
            self.play(Indicate(target,scale_factor=1.13,color=GREEN),run_time=safe_run(t))
        with self.beat("answer") as t:
            self.play(dot.animate.move_to(target.get_center()),arrows.animate.fade(0.65),run_time=safe_run(t))
        self.clear_all()
