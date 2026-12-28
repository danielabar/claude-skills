"""Example scene using the no-LaTeX helpers from vidlib: chemistry, sub/superscripts, fractions,
sums and integrals, a matrix, labeled axes with a curve, and a table. Not part of a video; used to
test and to copy from.

Render a still:  <manim_bin> -qm -s --media_dir <project>/media formulas_example.py FormulaSheet
(settings.py prints manim_bin; without --media_dir the output lands in the current folder.)
(timing.json is not needed because this is a plain Scene.)
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "scripts"))
from vidlib import *  # noqa: F401,F403


class FormulaSheet(Scene):
    def construct(self):
        reaction = chem("C6H12O6 + 6 O2 -> 6 CO2 + 6 H2O", 36)
        ion = chem("Ca^2+ + 2 Cl^- <=> CaCl2", 32)
        rel = rich("E = mc^2     ΔG = ΔH − TΔS     x_i^2 + y_{ij} = 10^{-3}", 32)
        stat = Text("p < 0.001    95% CI: 89.3–96.8    ± ≈ ≥ α β μ", font_size=28)
        top = VGroup(reaction, ion, rel, stat).arrange(DOWN, buff=0.22).to_edge(UP, buff=0.3)

        eq = VGroup(rich("sum of 1 to n =", 28), frac("n(n + 1)", "2", 30)).arrange(RIGHT, buff=0.25)
        s = big_op("sum", "k=1", "n", "k^2", 28)
        i = big_op("int", "0", "1", "x^2 dx", 28)
        m = matrix_text([["1", "0"], ["0", "1"]], 28)
        row = VGroup(eq, s, i, m).arrange(RIGHT, buff=0.55).next_to(top, DOWN, buff=0.35)

        ax, labels = labeled_axes([0, 10, 2], [0, 100, 25], "days", "% of cells", 4.4, 1.5, 18)
        curve = ax.plot(lambda x: 100 * (1 - np.exp(-0.4 * x)), color=YELLOW)
        chart = VGroup(ax, labels, curve).to_edge(DOWN, buff=0.25).shift(LEFT * 3.0)
        tbl = text_table([["control", "12"], ["treated", "47"]], ["group", "count"], 22, 0.6)
        tbl.to_corner(DR, buff=0.5)
        self.add(top, row, chart, tbl)
