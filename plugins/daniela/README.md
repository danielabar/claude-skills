# daniela

Odds and ends I find useful.

## Skills

- `git-explain-diff`: explain a PR, branch, or local diff as an interactive HTML page with background, intuition, code walkthrough, and quiz. Usage: `/daniela:git-explain-diff [PR number/URL | branch | blank for current diff]`
  - Adapted from [Geoffrey Litt's explain-diff prompt](https://gist.github.com/geoffreylitt/a29df1b5f9865506e8952488eac3d524).
- `contract-review`: review a personal contract (lease, job offer, car purchase, insurance, renovation, subscription, terms of use and so on) from your side: harmful and missing terms in plain English, replacement wording, and a message to send. Usage: `/daniela:contract-review`, or ask to review a contract.
  - Inspired by Leo Mann's interview on [The Jordan Harbinger Show](https://www.jordanharbinger.com/leo-mann-dont-sign-that-contract-before-you-listen-to-this/). Not affiliated with or endorsed by either.
  - Not legal advice. It can make mistakes.
  - Built around Ontario and Canadian law. The law references in its checklists can go out of date (written December 2026).
  - Legal lookups send search terms to api.a2aj.ca and ontario.ca, and it may also search the web. It is instructed to use general terms only, never names or contract text.
  - Needs `python3`; `pandoc` for Word files and web pages. Reviews are saved in `~/contract-reviews/`.
