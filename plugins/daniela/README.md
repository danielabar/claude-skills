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
- `video-explainer`: turn a research paper, article, notes, code or just a topic into a narrated, animated explainer video for people new to the subject. You approve the script before anything is rendered. Usage: `/daniela:video-explainer`, or ask for an explainer video.
  - Needs an Apple Silicon Mac with macOS 14 or later, [Homebrew](https://brew.sh) and Apple's command line tools. The skill checks for everything else, shows what is missing with sizes, and asks before installing.
  - Space on disk: about 750 MB for the full setup (Manim, the Kokoro voice and its model), or 280 MB for the quick setup, which uses the built-in Mac voice. Homebrew packages (`ffmpeg`, `uv`, `cairo`, `pango`, `pkg-config`) add up to about 430 MB, and `poppler`, for PDFs, about 150 MB. Python 3.11 adds about 100 MB if you don't have it.
  - The voice and the rendering run on your Mac. Claude reads the source you give it, and for a topic it searches the web.
  - It can make mistakes. Check the script against its sources before you approve it.
  - Tools go in `~/.local/share/video-explainer/`, settings in `~/.config/video-explainer/`, and videos in `~/video-explainer/`. You can choose other folders for the tools and videos, or use a Manim or Kokoro you already have.
  - Licences: this repo and [`kokoro-onnx`](https://github.com/thewh1teagle/kokoro-onnx) are MIT. The [Kokoro model and voices](https://huggingface.co/hexgrad/Kokoro-82M) are Apache 2.0. Kokoro's Python package uses `phonemizer` and eSpeak NG, which are GPL 3.0; they are installed separately and not included here.
  - The example is based on Thomas et al., "Orbital period change of Dimorphos due to the DART kinetic impact", *Nature* 616, 448-451 (2023), [doi:10.1038/s41586-023-05805-2](https://doi.org/10.1038/s41586-023-05805-2). Not affiliated with or endorsed by the authors.
- `work-log`: keep a `worklog.md` while Claude does a task (commands and results, status, challenges, deviations), for auditing or for another agent to resume. Usage: `/daniela:work-log [task or plan path]`. It also stacks with another skill at the start of a message, for example `/compound-engineering:ce-work /daniela:work-log path/to/plan.md`.
