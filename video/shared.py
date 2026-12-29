"""Schematic, deliberately illustrative distribution visuals for this paper."""
from kit.stage import *

DATA = [(0.75,0.7),(1.1,1.2),(1.5,0.8),(2.0,1.0),(1.3,1.8),(2.2,1.8),(0.5,1.5),(1.8,2.3)]
MODEL = [(-2.0,-0.8),(-1.5,-1.3),(-2.1,-1.7),(-1.0,-0.7),(-0.6,-1.6),(-1.8,-2.2),(-0.8,-2.3),(-2.6,-1.3)]

def cloud(points, color, shift=ORIGIN):
    return VGroup(*[Dot(np.array([x,y,0])+shift, radius=0.12, color=color) for x,y in points])

def field():
    arrows=VGroup()
    for x in (-3,-1.5,0,1.5,3):
        for y in (-1.5,0,1.5):
            a=Arrow([x,y,0],[x+0.45,y+0.20+0.07*x,0],buff=0,stroke_width=3,max_tip_length_to_length_ratio=0.3,color=DIM)
            arrows.add(a)
    return arrows

def scale_bar(name, value, color, width=7):
    lab=T(name,34,FG)
    bar=Rectangle(width=width*value,height=0.38,stroke_width=0,fill_color=color,fill_opacity=0.85)
    return VGroup(lab,bar).arrange(DOWN,buff=0.22,aligned_edge=LEFT)

def title(text):
    return heading(text)

def safe_run(t, fraction=0.7):
    return max(0.3,t*fraction)
