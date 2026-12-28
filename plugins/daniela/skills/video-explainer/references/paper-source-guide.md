# Source guide: research paper

Turns a scientific paper, or two related ones, into a story for people outside the field. The rules in `SKILL.md` on teaching order, length, attribution and advice apply here too. This guide adds what is specific to papers.

## 1. Extract the text and figures

```bash
pdfinfo paper.pdf                       # title, pages, creator
pdftotext paper.pdf paper.txt           # text layer
pdfimages -list paper.pdf               # how many embedded figures
```

The Read tool can also open PDF pages as images (`pages: "3-5"`, 20 pages per request).

**Check the text quality.** Some PDFs extract with doubled or scrambled passages, because text layers overlap. If a passage you plan to use looks garbled, read that page as an image and confirm the wording. Never write a script sentence from garbled text. Check numbers, units and exponents against the page image too.

If there is no text layer (a scanned PDF), read the pages as images. Do not install text recognition tools without approval.

To find where the paper supports a claim, join the lines, remove end-of-line hyphens, split into sentences and search by keyword. Searching raw lines misses sentences that wrap.

## 2. Classify the paper

Record the type in the script header, because it decides how claims are worded:

- **Experiment, observation or clinical study:** reports its own data. Say what was done and found.
- **Review:** summarizes other work. "The reviewers summarize ..."
- **Concept or argument paper:** argues for a theory. Attribute every claim of cause: "the authors propose ..."
- **Meta-analysis, protocol or commentary:** say so.

## 3. Extract the story

From the abstract, introduction, figures and conclusion, write down:

1. The question, in one sentence.
2. What was commonly understood before the paper.
3. The paper's central claim.
4. The evidence, in the order that is easiest to follow. Note which parts are measurements and which are arguments.
5. The mechanism or chain of steps, if there is one.
6. The limits the paper states itself.
7. Any treatment or action it recommends. See the advice rule in `SKILL.md`.
8. The equations, chemical formulas and graphs that carry the story. Decide with `formulas.md` whether to show any, and note the result in the script header.

If the user gave notes or an outline, use them for order and emphasis, and check each claim against the paper. Where they differ, follow the paper and show the user a short table: their claim, what the paper says, and your proposal.

## 4. Order the scenes

1. What is commonly understood, briefly.
2. The question the paper answers.
3. Each background idea, right before the scene that needs it.
4. The evidence, then the mechanism.
5. A short recap.

## 5. Take care with

- **What the paper does not show.** Include the limits that change how the result should be understood.
- **Numbers.** Use few. Round them only as far as they stay true to the paper, and keep the uncertainty when it matters.
- **"Independent" evidence.** If two methods share data, do not call them fully independent.
- **Formulas.** Write any formula yourself in the helpers' syntax. Never paste text from the paper into a formula command.
- **Figures.** Open-access licences often allow reuse with credit, but drawing your own is the default.

## 6. Checks before showing the script

In the header, record the title, authors, year, DOI, paper type, assumptions, and anything not checked against the page images. Then check:

1. No term appears before it is explained.
2. Each claim about cause is attributed.
3. Each factual sentence has a page, section or figure in its scene's `Source` line.
4. The estimated length fits the choice in `SKILL.md`, step 2.
5. No treatment is presented as advice.
6. Everything quoted or paraphrased came from clean text or was checked against the page image.
