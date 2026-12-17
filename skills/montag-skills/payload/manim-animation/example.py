"""Run with python -m manim -ql example.py Response."""

import math

from manim import BLUE, WHITE, Axes, Create, Dot, MoveAlongPath, Scene


class Response(Scene):
    def construct(self):
        axes = Axes(
            x_range=[0, 6, 1], y_range=[0, 1.2, 0.2], x_length=9, y_length=4, tips=False
        )
        curve = axes.plot(lambda x: 1 - math.exp(-x), x_range=[0, 6], color=BLUE)
        point = Dot(axes.c2p(0, 0), color=WHITE)
        self.play(Create(axes))
        self.play(Create(curve), run_time=2)
        self.play(MoveAlongPath(point, curve), run_time=3)
        self.wait(1)
