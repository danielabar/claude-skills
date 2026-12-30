---
name: work-log
description: Keep a worklog.md while doing a task, recording every command and its result, status, challenges and deviations, so the work can be audited and another agent can resume it. Use when the user asks for a worklog, work log or audit trail, alone or together with another skill such as ce-work.
argument-hint: "[task, plan path, or blank to log the current work]"
---

# Work log

Keep a `worklog.md` while doing the task. It has two readers: a person auditing what was done, and an agent with no other context who has to finish the job.

## What to do

The text given with this skill describes the task.

- If another skill or instruction covers how to do the task (for example `ce-work`), follow it for the work and use this skill only for the log. Do not do the task twice.
- Otherwise do the task and log it.
- If there is no task text, log the work already under way. Add earlier steps of this conversation first, and mark any that are reconstructed from memory.

A worklog does not give permission for anything. If the user asked for no changes, or for approval before acting, that still applies; writing the worklog itself is fine.

## Where the file goes

Use the first that applies:

1. A path the user gave.
2. An existing `worklog.md` for this task. Read it, check that its last entries match the real state of the files, then continue it.
3. Next to the plan or writeup the task comes from, if it is in its own folder.
4. `scratch/<short-task-name>/worklog.md` in the project.

If that folder already holds a worklog for a different task, make a new folder. Tell the user the path, and whether git ignores it.

## When to write

- The worklog is the first file you write. Create it before you create or edit any other file and before any command that changes something, however small the task. Include what was already run to investigate.
- Update it after each step, before starting the next. Do not write it up at the end: the session can stop at any point.
- Before a command that is slow, destructive or affects something outside the project, record that you are about to run it. Add the result afterwards.

## What it contains

```markdown
# Worklog: <task>

Plan: <link, if any>. Started: <date>.

## Status

<In progress | Blocked | Done>. <One or two sentences: where things stand.>

- [x] <finished step>
- [ ] <remaining step>

## Log

1. `<command>` -> <result>

## Challenges and deviations

## To resume

<Next action, anything needed that is not written above, and how to undo the changes so far.>
```

## Rules for the log

- Record every command you run, including failed ones, retries, mistakes and repeats: a command run twice gets two entries or one entry marked "run twice". Also record file edits (path and what changed), other tool calls that change something, and approvals or decisions from the user.
- Write commands as run. Put long or multi-line ones in a fenced block under the entry. Save throwaway scripts needed to repeat a step next to the worklog and link them.
- Give the actual result: exit status or the key output or error line. Do not write that something passed unless you saw it pass. State what was not checked.
- Record each departure from the plan or request, and why.
- Never write secrets, tokens, passwords, personal details or full environment dumps. Replace them with `<redacted>`.
- Use a numbered list for the log, not a table. Commands with pipes and newlines break tables.
- Work done by a subagent: ask it to report its commands and results, and record them. If it reports only a summary, say so.

## When finishing

Update the status, checklist and "To resume" so they are true now. In the final reply, give the worklog path and say what is left.
