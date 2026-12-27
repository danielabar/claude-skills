---
name: git-explain-diff
description: Explain a code change (PR, branch, or local diff) as a rich, interactive single-file HTML page with background, intuition, code walkthrough, and quiz
argument-hint: "[PR number/URL | branch | blank for current diff]"
allowed-tools:
  - Read
  - Grep
  - Glob
  - Write
  - Bash(git:*)
  - Bash(gh pr view:*)
  - Bash(gh pr diff:*)
---

# Git Explain Diff

Adapted from [Geoffrey Litt's explain-diff prompt](https://gist.github.com/geoffreylitt/a29df1b5f9865506e8952488eac3d524).

Make a rich, interactive explanation of the specified code change. Useful when reviewing a PR and you need to understand exactly what changed and why.

**CRITICAL:** Do not put `#` comments inside Bash command blocks.

## Step 1: Identify the change

Target: `$ARGUMENTS`

- PR number or URL → `gh pr view <pr>` for context, `gh pr diff <pr>` for the diff
- Branch name → `git diff <base>...<branch>` (base is usually `master` or `develop`)
- Blank → the current branch's diff against its base, plus any uncommitted changes

If the target is ambiguous, ask before continuing.

## Step 2: Write the explanation

It should have these sections:

- Background: Explain the existing system relevant to this change. (You should broadly explore surrounding code for this.) We don't know how much the reader already knows, so include a deep background for beginners (note that it can be skipped if the reader is already familiar), and then a more narrow background directly relevant to the change.
- Intuition: Explain the core intuition for the code change. The focus here is to explain the essence, not the full details. Use concrete examples with toy data. Use figures and diagrams liberally.
- Code: Do a high-level walkthrough of the changes to the code. Group/order the changes in an understandable way.
- Quiz: Come up with five questions that test the reader's knowledge of this PR. This should be medium difficulty, difficult enough that you actually need to understand the substance of the PR to answer them, but not gotchas. The goal is to help the reader make sure that they've actually understood. These should be presented as interactive multiple-choice questions, and when the user clicks, it tells them whether they were correct and gives feedback.

## Format

- Output a single self-contained HTML file which includes CSS and JavaScript. Make the whole thing one long page with section headers and a table of contents. Don't use tabs for the top-level structure. Basic responsive styling so you can view it on a phone is nice too.
- Save the file outside the code repo so it stays out of version control: the OS temp dir (`/tmp` on macOS/Linux, `$env:TEMP` on Windows). The filename must start with today's date in `YYYY-MM-DD-` format so files stay time-sorted. For example: `/tmp/2026-01-12-explanation-<slug>.html`. Tell the user the full path when done.
- Please write the Background, Intuition, and Quiz sections with the clarity and flow of Martin Kleppmann, making them engaging and written in classic style. Transitions between sections should be smooth.
- Write the Code section about 80% of the way to ASD-STE100 (Simplified Technical English). Precision matters more than flow here. Full STE reads robotic, so apply its core rules without being strict:
  - Keep sentences short, about 20 words or fewer.
  - One idea per sentence.
  - Use active voice and name the actor: "`InvoiceService` sends the invoice to Stripe", not "the invoice is sent".
  - Use one term for one thing. Do not alternate synonyms for the same class, method, or concept.
  - Prefer plain, common words. Technical names (classes, methods, packages, services) are fine.
  - Use lists for sequences of steps.
- Some tips on diagrams. Ideally, you should pick a small number of diagram families that can be reused throughout the explanation to explain various cases. Some useful kinds of diagrams:
  - A very simplified version of the UI that the user sees in the app, to explain UI changes.
  - A system diagram showing data flow or communication between components. Make sure to include example data here!
- Don't use ASCII diagrams. Always use simple HTML designs for your diagrams, HTML lists for lists of things, etc.
  - For code blocks, always use `<pre>` tags. If you use a custom styled div instead, it **must** have
    `white-space: pre-wrap` in its CSS, or the browser will collapse all newlines into a single line.
    Before saving the file, scan each code block in the HTML source and confirm its CSS includes
    `white-space: pre` or `pre-wrap`.
- Use callouts for key concepts or definitions, important edge cases, etc.
  - Callouts can be styled with a distinct background color, border, or icon to make them stand out.
  - Ensure that callouts are concise and directly relevant to the surrounding content.
