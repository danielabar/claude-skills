# Manim patterns and pitfalls

Written for Manim Community 0.21. Helpers are in `<skill dir>/scripts/vidlib.py`; start `scenes.py` with `from vidlib import *`, and `build.py` makes that import work. A full working example: `<skill dir>/examples/dart/scenes.py`.

## Sync model

The audio is the clock. Each scene class sets `N`, builds its visuals in `construct`, and calls `self.at(k)` before the animations that go with sentence k. `at(k)` waits until sentence k starts; `finish()` waits for the end of the audio.

```python
class Scene3(Narrated):
    N = 3
    def construct(self):
        self.play(Create(orbit), run_time=1.5)    # sentence 0 visuals
        self.at(1)
        self.play(FadeIn(label), run_time=1.2)    # sentence 1 visuals
        self.finish()
```

Rules:
- Animations for sentence k must take less time than sentence k's audio. Otherwise `at(k+1)` prints `WARN scene N: sentence k+1 starts at ... (late by ...)` and the picture falls behind the voice. `build.py` prints these. Shorten `run_time` or move work to a shorter earlier beat.
- Use `self.time` (not `self.renderer.time`) for elapsed time. Waits are rounded to whole frames, so the helper recalibrates to absolute times and drift does not accumulate.
- A `run_time` of zero or less is rejected by Manim. `at()` skips waits shorter than 1.5 frames for this reason.
- First animation of a scene starts at t = 0, when the first word is spoken. If a title needs a moment first, let it write in while sentence 0 plays.
- Put 1 to 2 beats per sentence at most. One new visual element per idea.

## Layout

- Frame at 720p is 14.2 wide by 8 high (units), origin at center, x from -7.1 to 7.1.
- Font sizes: titles 40 to 46, labels 24 to 30. Under 22 is hard to read at 720p. Keep labels short; break long ones with `\n`.
- Keep content inside x of +/-6.6 and y of +/-3.6. Check label widths: about 0.13 units per character at size 24.
- Avoid overlapping labels: place labels with `next_to(obj, DOWN, buff=0.25)` and then check the contact sheet.
- Clear the screen (`FadeOut` a VGroup) between ideas instead of stacking more than about 8 labeled things.
- Align list items with `VGroup(...).arrange(DOWN, aligned_edge=LEFT)`. Items added one at a time should still be positioned up front.
- Use color consistently: same thing, same color, in every scene. Name the colours once at the top of `scenes.py`.

## LaTeX is not used

These call LaTeX and will fail: `Tex`, `MathTex`, `Title`, `BulletedList`, `BraceLabel`, `DecimalNumber`, `Integer`, `Matrix`, `Axes` or `NumberLine` with `include_numbers=True`, and `Table` with its default cell type.

What works instead (tested): chemistry formulas, sub/superscripts, stacked fractions, sums and integrals, small matrices, graphs with numbered axes, and tables, all drawn from `Text`. Use the helpers in `vidlib.py` (`chem`, `rich`, `frac`, `big_op`, `matrix_text`, `labeled_axes`, `text_table`) and read `references/formulas.md`, which also says when to show an equation at all and what the helpers cannot draw. `Brace` (without a label), `Arrow`, `Line`, `Circle`, `Ellipse`, `Polygon`, `FunctionGraph`, `Cross` and `MarkupText` are fine.

## Useful building blocks

- Formula, chart and table helpers: see above. Shapes in `vidlib.py`: `make_box`, `make_slider`, `make_battery`, `make_bolt`. Put any other shape a video needs in its own `scenes.py`.
- Process or chain: `make_box` x N, `arrange(RIGHT, buff=0.8)`, `Arrow` between them, reveal one per sentence.
- Swap or compare: two rows of objects, move one item from A to B with `animate.move_to`, caption the result.
- Timeline: `Arrow` along the bottom, a vertical tick with a label, a shaded `Rectangle` for a span.
- Emphasis: `Indicate`, `Circumscribe`, `SurroundingRectangle`, color change. Do not use `Flash` heavily.

## Quality and rendering

- `-ql` (480p15) while iterating, `-qh --fps 30` (1080p30, build.py quality `y`) for the deliverable, `-qm` (720p30) if a smaller file is wanted, `-qh` (1080p60) only if asked. Render time grows quickly with quality.
- Render from the project folder so `timing.json` and `scenes.py` resolve; `build.py` does this.
- Manim writes partial movie files under `media/`. They can be deleted after assembly.

## Verify by looking

Exit codes and `ffprobe` cannot see overlapping labels, text off the edge, or tiny text. Run `contact_sheets.py`, open the sheets with the Read tool, fix problems, re-render those scenes (`build.py --skip-audio --scenes N`), and look again. Do this at `-ql` before the final `y` render.

## Pitfalls seen so far

- Most `at()` warnings come from `FadeOut` + `Write` pairs of 1 s each at a sentence start. Budget the whole sentence, not each animation.
- Small objects placed inside a larger one by computed angles can land on top of each other. Give them explicit positions.
- Two labels near each other (for example a result caption and the next label): leave at least 0.3 units between text blocks.
- An `Arrow` label placed `DOWN` can collide with the label of the object below it. Try `UP`.
- Leave some slack in every sentence. The Mac voice and Kokoro speak at different speeds, so animations that just fit one voice may run late with the other.
