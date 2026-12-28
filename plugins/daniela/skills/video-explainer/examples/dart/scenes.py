"""Scenes for the DART example. Build a copy of this folder, so audio and video stay out of the skill."""
import random

from vidlib import *

# The same thing has the same colour in every scene.
C_BIG, C_SMALL, C_CRAFT, C_DEBRIS = GREY_B, BLUE_C, YELLOW, ORANGE


def room(scene, k):
    """Seconds left before sentence k starts, less a short margin. Lets a movement fill its sentence."""
    return max(scene.starts[k] - scene.time - 0.3, 0.5)


class Scene1(Narrated):
    N = 1

    def construct(self):
        center = np.array([1.5, -1.1, 0])
        small = Dot([1.5, 1.2, 0], radius=0.25, color=C_SMALL)
        craft = Dot([-6.2, 1.2, 0], radius=0.12, color=C_CRAFT)
        date = lab("26 September 2022", 28).move_to([-4.6, 0.3, 0])
        self.play(FadeIn(self.title("A crash on purpose"), small, craft, date), run_time=0.8)
        self.play(craft.animate.shift(RIGHT * 3), run_time=room(self, 1), rate_func=linear)

        self.at(1)
        dart = lab("DART", 28, C_CRAFT).next_to(craft, UP, buff=0.25)
        self.play(FadeIn(dart), run_time=0.6)

        self.at(2)
        name = lab("Dimorphos", 28, C_SMALL).next_to(small, UR, buff=0.15)
        self.play(FadeIn(name), run_time=0.6)
        big = Circle(radius=0.85, color=C_BIG, fill_opacity=0.5).move_to(center)
        orbit = Circle(radius=2.3, color=C_SMALL, stroke_width=2, stroke_opacity=0.6).move_to(center)
        self.play(FadeIn(big), FadeIn(lab("Didymos", 24).move_to(center)), Create(orbit), run_time=1.5)

        self.at(3)
        distance = small.get_left()[0] - craft.get_right()[0]
        self.play(VGroup(craft, dart).animate.shift(RIGHT * distance), run_time=1.0, rate_func=linear)
        # A head-on hit slows Dimorphos, so its new path stays inside the old one and touches it here.
        new = DashedVMobject(Circle(radius=2.0, color=C_CRAFT, stroke_width=3).move_to([1.5, -0.8, 0]), 50)
        self.play(FadeOut(craft, scale=3), FadeOut(dart), FadeIn(new),
                  FadeIn(lab("new path?", 28, C_CRAFT).move_to([5.1, -1.1, 0])), run_time=0.9)
        self.finish()


class Scene2(Narrated):
    N = 2

    def construct(self):
        center, radius = np.array([-3.3, -0.4, 0]), 1.9
        trips = ValueTracker(-1)  # trips around; the graph starts at 0

        def distance_from(t, where):
            """How far, in trips, the moon is from a point on its orbit."""
            d = (t - where) % 1
            return min(d, 1 - d)

        def shaded(t):  # Dimorphos inside the big shadow, three quarters of the way around
            return np.exp(-(distance_from(t, 0.75) / 0.06) ** 4)

        def brightness(t):  # the smaller dip is Dimorphos's shadow crossing Didymos
            return 1 - 0.5 * shaded(t) - 0.2 * np.exp(-(distance_from(t, 0.25) / 0.05) ** 4)

        def moon():
            t = trips.get_value()
            angle = PI / 2 + TAU * t
            return Dot(center + radius * np.array([np.cos(angle), np.sin(angle), 0]), radius=0.2,
                       color=interpolate_color(C_SMALL, GREY_E, shaded(t)))

        big = Circle(radius=0.7, color=C_BIG, fill_opacity=1, fill_color=GREY_D).move_to(center)
        orbit = Circle(radius=radius, color=C_SMALL, stroke_width=2, stroke_opacity=0.6).move_to(center)
        self.play(FadeIn(self.title("Timing the orbit"), big, orbit), run_time=0.6)
        self.add(always_redraw(moon))
        self.play(trips.animate.set_value(0), run_time=room(self, 1), rate_func=linear)

        self.at(1)
        ax = Axes(x_range=[0, 3, 1], y_range=[0, 1.2, 1], x_length=5.4, y_length=2.8,
                  axis_config={"include_ticks": False}).move_to([3.7, -0.2, 0])
        self.play(FadeIn(ax, lab("brightness", 24).next_to(ax, UP, buff=0.15).align_to(ax, LEFT),
                         lab("time", 24).next_to(ax, DOWN, buff=0.15).align_to(ax, RIGHT)), run_time=1.0)

        self.at(2)
        shadow = Rectangle(width=2.6, height=1.4, stroke_width=0, fill_color=GREY_D, fill_opacity=0.5)
        shadow.move_to(center + RIGHT * 1.3)
        sun = VGroup(*[Arrow([-6.5, y, 0], [-5.6, y, 0], buff=0, color=YELLOW, stroke_width=4)
                       for y in (-1.0, -0.4, 0.2)])
        self.play(FadeIn(shadow.set_z_index(-1), sun, lab("sunlight", 24, YELLOW).move_to([-5.95, 0.75, 0]),
                         lab("shadow", 24).move_to(center + np.array([2.4, -1.0, 0]))), run_time=0.6)
        curve = always_redraw(lambda: ax.plot(brightness, x_range=[0, max(trips.get_value(), 0.01), 0.01],
                                              color=C_SMALL, use_smoothing=False))
        self.add(curve)
        self.play(trips.animate.set_value(0.85), run_time=room(self, 3), rate_func=linear)

        self.at(3)
        self.play(trips.animate.set_value(3), run_time=room(self, 4) - 0.6, rate_func=linear)
        ticks = VGroup(*[DashedLine(ax.c2p(x, 0), ax.c2p(x, 0.5), color=YELLOW) for x in (0.75, 1.75, 2.75)])
        self.play(FadeIn(ticks), run_time=0.5)

        self.at(4)
        trip = DoubleArrow(ax.c2p(0.75, 0.2), ax.c2p(1.75, 0.2), buff=0.05, color=YELLOW, stroke_width=4,
                           max_tip_length_to_length_ratio=0.1)
        self.play(GrowFromCenter(trip), run_time=0.7)
        self.play(FadeIn(lab("Before: 11 h 55 min", 30, YELLOW).move_to([3.7, -2.6, 0])), run_time=0.7)
        self.finish()


class Scene3(Narrated):
    N = 3

    def row(self, y, name, width, value, color, style="solid"):
        """A bar with its name on the left and its value on the right."""
        bar = Rectangle(width=width, height=0.5, color=color, stroke_width=3,
                        fill_opacity=0.6 if style == "solid" else 0)
        bar.move_to([-2.6 + width / 2, y, 0])
        label = lab(name, 24)
        return VGroup(label.move_to([-6.5 + label.width / 2, y, 0]), bar,
                      lab(value, 24, color).next_to(bar, RIGHT, buff=0.2))

    def construct(self):
        minute = 0.15  # width of one minute in the lower bars
        self.play(FadeIn(self.title("Seven minutes or thirty-three?"),
                         self.row(2.1, "One trip before", 6.8, "11 h 55 min", C_SMALL),
                         lab("How much shorter?", 28).move_to([-6.5, 0.3, 0], aligned_edge=LEFT)), run_time=0.8)
        self.play(FadeIn(self.row(-0.5, "Craft's push only", 7 * minute, "about 7 min", C_CRAFT)), run_time=0.8)

        self.at(1)
        self.play(FadeIn(self.row(-1.3, "Earlier models", 40 * minute, "over 40 min", GREY_B, "outline")),
                  run_time=1.0)

        self.at(2)
        self.play(FadeIn(self.row(1.3, "One trip after", 6.8 * 11.372 / 11.92148, "11 h 22 min", C_SMALL)),
                  run_time=1.0)

        self.at(3)
        measured = self.row(-2.1, "Measured", 33 * minute, "33 min, ± 1", C_DEBRIS)
        self.play(FadeIn(measured[0]), GrowFromEdge(measured[1], LEFT), run_time=1.0)
        self.play(FadeIn(measured[2]), run_time=0.4)

        self.at(4)
        methods = VGroup(lab("Method 1: telescopes", 24), lab("Method 2: telescopes + radar", 24))
        methods.arrange(RIGHT, buff=1.2).move_to([0, -3.1, 0])
        self.play(FadeIn(methods[0]), run_time=0.7)
        self.play(FadeIn(methods[1]), run_time=0.7)
        self.finish()


class Scene4(Narrated):
    N = 4

    def construct(self):
        small = Circle(radius=0.8, color=C_SMALL, fill_opacity=0.6).move_to([0.5, 0.6, 0])
        name = lab("Dimorphos", 24).next_to(small, UP, buff=0.2)
        self.play(FadeIn(self.title("The extra push"), small, name), run_time=0.7)
        question = lab("?", 46, C_DEBRIS).next_to(small, RIGHT, buff=0.5)
        self.play(FadeIn(question), run_time=0.5)

        self.at(1)
        rng = random.Random(4)
        hit = small.get_left()
        debris = VGroup(*[Dot(hit, radius=rng.uniform(0.04, 0.1), color=C_DEBRIS) for _ in range(30)])
        paths = [np.array([-rng.uniform(1.0, 2.6), rng.uniform(-0.9, 0.9), 0]) for _ in debris]
        self.play(FadeOut(question), *[d.animate.shift(p * 0.6) for d, p in zip(debris, paths)], run_time=1.2)
        debris_name = lab("debris", 28, C_DEBRIS).move_to([-2.6, 2.5, 0])
        self.play(FadeIn(debris_name), run_time=0.4)

        self.at(2)
        self.play(*[d.animate.shift(p) for d, p in zip(debris, paths)],
                  VGroup(small, name).animate.shift(RIGHT * 2.5), run_time=room(self, 3), rate_func=linear)

        self.at(3)
        craft = Arrow([-4.5, -1.6, 0], [-2.7, -1.6, 0], buff=0, color=C_CRAFT, stroke_width=8)
        extra = Arrow([-2.6, -1.6, 0], [2.6, -1.6, 0], buff=0, color=C_DEBRIS, stroke_width=8,
                      max_tip_length_to_length_ratio=0.08)
        self.play(GrowArrow(craft), FadeIn(lab("spacecraft's push", 24, C_CRAFT).next_to(craft, DOWN, buff=0.25)),
                  run_time=0.9)
        self.play(GrowArrow(extra), FadeIn(lab("extra push from debris", 24, C_DEBRIS).next_to(extra, DOWN, buff=0.25)),
                  run_time=1.2)

        self.at(4)
        self.play(*[FadeOut(m) for m in self.mobjects[1:]], run_time=0.5)
        old = DashedVMobject(Circle(radius=2.4, color=GREY_B).move_to([0, -0.4, 0]), 50)
        new = Circle(radius=2.1, color=C_SMALL).move_to([0, -0.1, 0])
        self.play(FadeIn(old, Circle(radius=0.8, color=C_BIG, fill_opacity=0.5).move_to([0, -0.4, 0]),
                         lab("old orbit", 24, GREY_B).move_to([3.4, -1.6, 0])), run_time=0.7)
        moon = Dot(new.get_top(), radius=0.2, color=C_SMALL)
        self.play(Create(new), FadeIn(moon, lab("new orbit", 24, C_SMALL).move_to([-3.2, 0.9, 0])), run_time=0.9)
        # A circle's path starts at its right, so begin a quarter of the way along to stay at the top.
        self.play(UpdateFromAlphaFunc(moon, lambda m, a: m.move_to(new.point_from_proportion((0.25 + a) % 1))),
                  run_time=max(self.total - self.time - 1.2, 1), rate_func=linear)
        self.finish()
