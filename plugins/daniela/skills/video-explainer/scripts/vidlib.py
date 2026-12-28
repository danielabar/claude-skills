"""Shared Manim helpers for video-explainer scenes: shapes, formulas, charts and the Narrated base class.

Use from a project's scenes.py (build.py puts this folder on the import path):

    from vidlib import *

    class Scene1(Narrated):
        N = 1
        def construct(self):
            ...
            self.at(1)       # wait until sentence 1 of this scene starts being spoken
            ...
            self.finish()    # wait until the scene's audio ends

Render with build.py, which also tells the scenes where timing.json is.
LaTeX is not used, so avoid Tex, MathTex, Title, BulletedList, BraceLabel, DecimalNumber, Integer, Matrix and
anything with automatic number labels. The helpers below (rich, chem, frac, big_op, matrix_text, labeled_axes,
text_table) draw formulas, charts and tables with Text only. See references/formulas.md for what needs more.
"""
import json
import os
import pathlib
import re

import numpy as np
from manim import *  # noqa: F401,F403  (re-exported to scene files)

_TIMING = None


def timing():
    global _TIMING
    if _TIMING is None:
        path = pathlib.Path(os.environ.get("VIDEO_TIMING", "timing.json"))
        _TIMING = json.loads(path.read_text())
    return _TIMING


# ---------- shapes ----------

def lab(text, size=30, color=WHITE):
    """Plain text label. Use size 24-28 for labels, 30-46 for titles (720p frame is 14.2 x 8 units)."""
    return Text(text, font_size=size, color=color)


def make_battery(level=3, w=1.8, h=0.9, color=GREEN_C):
    body = RoundedRectangle(corner_radius=0.12, width=w, height=h, color=WHITE, stroke_width=4)
    tip = Rectangle(width=0.16, height=h * 0.4, color=WHITE, fill_opacity=1, stroke_width=0)
    tip.next_to(body, RIGHT, buff=0)
    bars = VGroup(*[Rectangle(width=w * 0.2, height=h * 0.7, color=color, fill_opacity=0.9,
                              stroke_width=0) for _ in range(level)]).arrange(RIGHT, buff=0.1)
    bars.move_to(body.get_center())
    return VGroup(body, tip, bars)


def make_bolt(scale=0.5, color=YELLOW):
    pts = [(0.2, 0.5), (-0.2, 0.0), (0.0, 0.0), (-0.2, -0.5), (0.2, 0.05), (0.0, 0.05)]
    return Polygon(*[np.array([x * scale * 2, y * scale * 2, 0]) for x, y in pts],
                   color=color, fill_opacity=1, stroke_width=1)


def make_slider(label, color, handle_pos=1.0):
    """Vertical slider. handle_pos 1.0 = top, -1.0 = bottom. Returns (group, handle)."""
    track = RoundedRectangle(corner_radius=0.1, width=0.3, height=2.0, color=GREY_B, stroke_width=3)
    handle = Circle(radius=0.28, color=color, fill_opacity=0.9, stroke_width=2)
    handle.move_to(track.get_center() + UP * (handle_pos * 0.8))
    text = lab(label, 24, color).next_to(track, DOWN, buff=0.25)
    return VGroup(track, handle, text), handle


def make_box(text, color, w=2.7, h=1.8, size=24):
    """Rounded box with centered text, for flow diagrams. Break long text with \\n."""
    t = lab(text, size, WHITE)
    b = RoundedRectangle(corner_radius=0.15, width=w, height=h, color=color, stroke_width=4)
    t.move_to(b)
    return VGroup(b, t)


# ---------- formulas, charts and tables without LaTeX ----------
# These use Text/MarkupText only. Formula strings must be written by the skill, never copied from a source.

# Pango's default <sub>/<sup> are too small to read at 720p. Explicit size and rise (units 1/1024 pt) are tested.
_SUB = '<span size="75%" rise="-3000">'
_SUP = '<span size="75%" rise="5500">'


def _escape(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def _script_markup(s):
    """'x_i^2', 'a_{ij}', '10^{-3}' -> Pango markup with <sub>/<sup>. Escapes &, <, >."""
    s = _escape(s)
    s = re.sub(r"_\{([^}]*)\}", lambda m: f"{_SUB}{m.group(1)}</span>", s)
    s = re.sub(r"\^\{([^}]*)\}", lambda m: f"{_SUP}{m.group(1).replace('-', '−')}</span>", s)
    s = re.sub(r"_(\w)", lambda m: f"{_SUB}{m.group(1)}</span>", s)
    s = re.sub(r"\^(\w|[+-])", lambda m: f"{_SUP}{m.group(1).replace('-', '−')}</span>", s)
    return s


def rich(text, size=36, color=WHITE):
    """Text with subscripts and superscripts: rich("E = mc^2"), rich("x_i^2 + y_{ij}"). Greek letters and
    symbols (ΔG, ±, ≈, ≥, α, μ, →) can be typed directly. Use size 32 or more."""
    return MarkupText(_script_markup(text), font_size=size, color=color)


def chem(formula, size=36, color=WHITE):
    """Chemical formula or reaction. Digits right after a letter or ')' become subscripts;
    '->' becomes an arrow, '<=>' an equilibrium arrow; use ^ for charges: chem("Ca^2+ + 2 Cl^-").
    chem("C6H12O6 + 6 O2 -> 6 CO2 + 6 H2O")"""
    f = formula.replace("<=>", "⇌").replace("<->", "↔").replace("->", "→")
    f = _escape(f)
    f = re.sub(r"(?<=[A-Za-z\)])(\d+)", lambda m: f"{_SUB}{m.group(1)}</span>", f)
    f = re.sub(r"\^(\w*[+-]?|[+-])", lambda m: f"{_SUP}{m.group(1).replace('-', '−')}</span>", f)
    return MarkupText(f, font_size=size, color=color)


def frac(num, den, size=36, color=WHITE):
    """Stacked fraction from two strings (sub/superscript syntax allowed): frac("a", "b + c")."""
    n, d = rich(num, size, color), rich(den, size, color)
    bar = Line(LEFT, RIGHT, color=color, stroke_width=3).set_width(max(n.width, d.width) + 0.3)
    return VGroup(n, bar, d).arrange(DOWN, buff=0.12)


def big_op(op="sum", lower="", upper="", body="", size=36, color=WHITE):
    """Sum, product or integral with limits and a body: big_op("sum", "k=1", "n", "k").
    op is "sum", "prod" or "int". Returns a group laid out left to right."""
    sym = {"sum": "∑", "prod": "∏", "int": "∫"}[op]
    s = Text(sym, font_size=int(size * 1.9), color=color)
    up = rich(upper, int(size * 0.6), color) if upper else None
    lo = rich(lower, int(size * 0.6), color) if lower else None
    parts = VGroup(s)
    if op == "int":
        if up:
            parts.add(up.next_to(s, UR, buff=0.0).shift(LEFT * 0.25))
        if lo:
            parts.add(lo.next_to(s, DR, buff=0.0).shift(LEFT * 0.45))
    else:
        if up:
            parts.add(up.next_to(s, UP, buff=0.08))
        if lo:
            parts.add(lo.next_to(s, DOWN, buff=0.08))
    out = VGroup(parts)
    if body:
        out.add(rich(body, size, color).next_to(parts, RIGHT, buff=0.25))
    return out


def matrix_text(rows, size=32, color=WHITE, gap=0.6):
    """Small matrix of strings with square brackets: matrix_text([["1", "0"], ["0", "1"]])."""
    nrow, ncol = len(rows), len(rows[0])
    cells = VGroup(*[rich(str(c), size, color) for r in rows for c in r])
    cells.arrange_in_grid(rows=nrow, cols=ncol, buff=(gap, 0.3))
    h, w = cells.height + 0.3, cells.width + 0.4
    cx, cy = cells.get_center()[0], cells.get_center()[1]

    def bracket(side):
        x = cx + side * w / 2
        top, bot = cy + h / 2, cy - h / 2
        return VGroup(Line([x, top, 0], [x, bot, 0], color=color, stroke_width=3),
                      Line([x, top, 0], [x - side * 0.2, top, 0], color=color, stroke_width=3),
                      Line([x, bot, 0], [x - side * 0.2, bot, 0], color=color, stroke_width=3))

    return VGroup(cells, bracket(-1), bracket(1))


def _fmt(v):
    return f"{int(v)}" if float(v).is_integer() else f"{v:g}"


def labeled_axes(x_range, y_range, x_label="", y_label="", x_length=6.0, y_length=3.2, size=22):
    """Axes with numbered ticks drawn as Text (no LaTeX). x_range/y_range = [min, max, step].
    Returns (axes, labels). Plot with axes.plot(lambda x: ...), place points with axes.c2p(x, y),
    and add VGroup(axes, labels) to the scene."""
    ax = Axes(x_range=x_range, y_range=y_range, x_length=x_length, y_length=y_length,
              axis_config={"include_numbers": False, "include_tip": True})
    labels = VGroup()
    for v in np.arange(x_range[0], x_range[1] + 1e-9, x_range[2]):
        labels.add(Text(_fmt(v), font_size=size).next_to(ax.c2p(v, y_range[0]), DOWN, buff=0.15))
    for v in np.arange(y_range[0], y_range[1] + 1e-9, y_range[2]):
        labels.add(Text(_fmt(v), font_size=size).next_to(ax.c2p(x_range[0], v), LEFT, buff=0.15))
    if x_label:
        labels.add(Text(x_label, font_size=size + 4).next_to(ax, DOWN, buff=0.7))
    if y_label:
        labels.add(Text(y_label, font_size=size + 4).rotate(PI / 2).next_to(ax, LEFT, buff=0.8))
    return ax, labels


def text_table(rows, headers=None, size=26, scale=1.0):
    """Table of strings drawn with Text (no LaTeX): text_table([["control", "12"], ["treated", "47"]], ["group", "count"])."""
    kwargs = {"col_labels": [Text(h, font_size=size, weight=BOLD) for h in headers]} if headers else {}
    t = Table([[str(c) for c in r] for r in rows], element_to_mobject=lambda s: Text(s, font_size=size),
              include_outer_lines=True, **kwargs)
    return t.scale(scale)


# ---------- base scene ----------

class Narrated(Scene):
    """A scene whose visuals are timed to its narration audio.

    Set N to the scene number in script.md. timing.json (written by build_audio.py) gives the start time
    of every sentence and the total audio length for each scene.
    """
    N = 0

    def setup(self):
        data = timing()[str(self.N)]
        self.starts = data["starts"]
        self.total = data["duration"]

    def at(self, k):
        """Wait until sentence k starts. Prints a warning if earlier animations ran past that time."""
        target = self.starts[k]
        dt = target - self.time
        if dt > 1.5 / config.frame_rate:
            self.wait(dt)
        elif dt < -0.25:
            print(f"WARN scene {self.N}: sentence {k} starts at {target:.2f}s, visuals at {self.time:.2f}s "
                  f"(late by {-dt:.2f}s)")

    def finish(self):
        """Wait until the scene's audio ends (audio includes a 1 s silent tail)."""
        dt = self.total - self.time
        if dt > 1.5 / config.frame_rate:
            self.wait(dt)
        else:
            print(f"WARN scene {self.N}: visuals ({self.time:.2f}s) longer than audio ({self.total:.2f}s)")

    def title(self, text, color=WHITE):
        return lab(text, 40, color).to_edge(UP, buff=0.4)
