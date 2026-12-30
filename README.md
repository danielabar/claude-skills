# claude-skills

A Claude Code plugin marketplace with Daniela's assorted skills.

## Install

```
/plugin marketplace add danielabar/claude-skills
/plugin install daniela@claude-skills
```

Skills appear as `/daniela:<skill-name>`.

## Update

```
claude plugin update daniela@claude-skills
```

## Skills

- `git-explain-diff`: explain a PR, branch, or local diff as an interactive HTML page with background, intuition, code walkthrough, and quiz.
- `contract-review`: review a personal contract (lease, job offer, subscription, terms of use and so on) from your side, in plain English. Not legal advice; built around Ontario and Canadian law. Legal lookups send general search terms to api.a2aj.ca and ontario.ca; law references in its checklists (written December 2026) can go out of date.
- `video-explainer`: turn a paper, article, codebase or topic into a short narrated, animated video. Needs an Apple Silicon Mac with macOS 14 or later, and guides you through installing its tools (up to about 1.5 GB on disk). Rendering and the voice run on your Mac; Claude reads the source and may search the web.
- `work-log`: keep a `worklog.md` while Claude does a task (commands and results, status, challenges, deviations), for auditing or for another agent to resume.

Details in [plugins/daniela/README.md](plugins/daniela/README.md).
