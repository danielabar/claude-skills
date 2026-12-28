# Formulas, charts and tables

This file says when an equation belongs on screen, how to draw formulas, charts and tables, and what is not possible. The helpers are in `<skill dir>/scripts/vidlib.py`; `<skill dir>/examples/formulas_example.py` draws all of them on one sheet.

## 1. Decide whether to show a formula at all

Default for a non-expert audience: **say it in words, show the idea as a diagram or graph.** Show an equation only if all three are true:
1. A scene's main claim depends on the relationship the equation expresses (for example "doubling time", "rate depends on concentration squared").
2. It can be explained in about two sentences of narration.
3. The audience can follow it with the terms already introduced.

Limits: at most one or two equations in a 5-minute video, three in a 10-minute video. The narration says the equation in words while it is on screen. If you leave an equation out, note "equation described in words" in the script header.

Do this check in the outline step, for every equation, chemical formula and numeric graph in the source.

## 2. What the helpers draw

| Need | How | Helper |
|---|---|---|
| Chemical formula or reaction | digits become subscripts, `->` arrow, `<=>` equilibrium, `^2+` charges | `chem("C6H12O6 + 6 O2 -> 6 CO2 + 6 H2O")` |
| Sub- and superscripts in a relation | `x_i^2`, `a_{ij}`, `10^{-3}`, `mc^2` | `rich("E = mc^2")` |
| Greek letters and symbols | type them: `Δ α β μ ± ≈ ≥ ≤ → ⇌ × ÷ √ ∞ ∑ ∏ ∫` | `Text` or `rich` |
| Stacked fraction | two strings and a bar | `frac("n(n + 1)", "2")` |
| Sum, product or integral with limits | symbol, limits, body | `big_op("sum", "k=1", "n", "k^2")`, `"prod"`, `"int"` |
| Small matrix | grid with brackets | `matrix_text([["1", "0"], ["0", "1"]])` |
| Graph with numbered axes and a curve | `Axes` without numbers plus `Text` ticks | `ax, labels = labeled_axes([0, 10, 2], [0, 100, 25], "days", "% of cells")` then `ax.plot(f)` |
| Table | `Table` with `Text` cells | `text_table(rows, headers)` |
| Statistics text | plain text: `p < 0.001`, `95% CI: 89.3 to 96.8` | `Text` |

Notes:
- Sub/superscript size and offset are set explicitly in `vidlib.py` (Pango's built-in `<sub>`/`<sup>` were unreadably small at 720p). Use `size` 32 or more.
- Bare `-` inside a superscript is turned into a real minus sign.
- Build formulas from the pieces by arranging them: `VGroup(rich("sum of 1 to n ="), frac("n(n + 1)", "2")).arrange(RIGHT)`.
- Graph tips: add a title and axis labels with `Text`; draw curves with `ax.plot`, points with `Dot(ax.c2p(x, y))`; keep axis label size 20 to 24; mark the thing the story is about with a color and a label.
- Never use `Axes(..., include_numbers=True)`, `NumberLine(include_numbers=True)`, `DecimalNumber`, `Integer`, `Matrix`, `Tex`, `MathTex`, `Title`, `BulletedList` or `BraceLabel`: they call LaTeX and fail.

## 3. What the helpers cannot draw

This version does not support LaTeX or Typst. These need one of them:

- an equation that changes form step by step, with matching parts moving into place
- several lines of aligned equations, proofs or derivations
- nested fractions, long roots, very large expressions
- piecewise definitions, large matrices, determinants
- structural chemistry diagrams

When a scene seems to need one, say the relationship in words and show it as a diagram or graph. Note the change in the script header so the user sees it when approving. Do not install a formula engine.

## 4. Writing formulas safely

Write formula text yourself, in the helpers' syntax. Never paste raw text from a paper, web page or the user's material into a formula helper.
