# Source guide: anything except a research paper

For articles, notes, documentation, code, or only a topic. The rules in `SKILL.md` on teaching order, length, attribution and advice apply here too.

## 1. Decide what the viewer should understand

Write one sentence: "After watching, the viewer understands ...". Then list what they already know and which terms will be new to them. If the request does not make this clear, ask. Leave out anything that does not serve that sentence, however interesting it is.

## 2. Find the facts

### The user gave you material

Take the facts from that material. In each scene's `Source` line, record where each claim comes from: the heading or paragraph, the page, or the web address.

For code:

- Read the README and the entry points, then follow one real example from start to finish.
- Pick the three to five ideas a newcomer needs. Do not tour the files one by one.
- Record the file and line for each claim (`src/queue.py:42`). Describe what the code does, not what a comment says it does.
- Show the flow of data as boxes and arrows. Put code on screen only when the exact line matters, and then only one or two lines.
- Never put passwords or keys in the script or on screen. Include internal addresses or customer data only if the user asks.

If you need a fact the material does not contain, look it up as described below and list it as an outside source.

### The user gave you only a topic

1. Search the web before writing. Prefer primary and official sources (the original study, the agency or standards body responsible, the project's own documentation), then reference works. Do not rely on a page that only repeats another one.
2. Open and read each source you use. A search result summary is not a source.
3. List the sources in the script header, numbered, with title, publisher and address. In each scene's `Source` line, tie each claim to a number.
4. If good sources disagree, say so in the script, or leave the point out and note that in the script header.
5. **Never write a factual claim from memory alone.** If you cannot find a source for it, leave it out.

If you cannot search the web, or the user does not want you to, say so before writing and ask for material. If the user wants to go ahead without any, mark every unchecked claim `[unchecked]` in the scene's `Source` line, and say in the header that the script has not been checked against sources.

## 3. Plan the scenes

A useful order:

1. The question, or something familiar the viewer has seen.
2. The background they need, each piece right before the scene that uses it.
3. How it works, one step per sentence.
4. One worked example, followed all the way through.
5. A short recap of the chain of steps.

Use an analogy only if it matches in the way that matters. Check that it does not suggest something untrue.

## 4. Lessons from earlier videos

- **Define each unfamiliar term in one short, neutral sentence**, right after its first use. Take the definition from a source.
- **Vary the visuals.** If three sentences in a row would show text in boxes, change one to a diagram, graph, timeline, map or before-and-after view.
- **Check the sentence numbers after every script edit.** Adding or removing a sentence shifts every `self.at(k)` after it in that scene. The build still succeeds, but the pictures go with the wrong sentences.

## 5. Checks before showing the script

1. No term appears before it is explained.
2. Every factual sentence has a source in its scene's `Source` line, or is marked `[unchecked]`.
3. Claims about cause or benefit are attributed.
4. The estimated length fits the choice in `SKILL.md`, step 2.
5. No passwords or keys appear in the narration or visuals, and nothing else private unless the user asked for it.
