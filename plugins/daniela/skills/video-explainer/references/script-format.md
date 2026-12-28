# script.md format

`<skill dir>/scripts/build_audio.py` parses `<project>/script.md`. Everything else in the file is for the human reader and is ignored by the parser, so the script doubles as the document the user approves.

## Required structure

```
## Scene 1: Hook

**Narration**

> Sentence one. Sentence two. Sentence three.

**Visuals:** what Manim draws, in order, matched to the sentences.

**New terms:** terms introduced in this scene (or "none").

**Source:** where each claim comes from (page, section, figure, web address, file and line, user note).
```

- Heading must be exactly `## Scene N: title` with N = 1, 2, 3, ... in order.
- `**Narration**` is followed by a blank line, then one blockquote line starting `> `. Put the whole narration on that one line. Blank line after it.
- The narration is split into sentences at `.`, `?` or `!` followed by a space. Each sentence is spoken as its own clip, so each sentence is a sync point: `self.at(k)` in scenes.py waits for sentence k (0-based) of that scene.
- Keep sentences short (under about 25 words). One idea each. Avoid a period inside a sentence ("U.S.", "Dr."): it splits the sentence.

## Writing for the voice

- Spell numbers the way they should be said ("two and a half billion", not "2.5 billion"). The voice reads digit-heavy text more slowly and less naturally.
- Avoid names the voice may mispronounce. If one is needed, ask the user how it is pronounced and add it to `pronunciations.json` (see below), then listen to the result.
- Acronyms: on-screen text keeps the real spelling. Put the spoken form in `pronunciations.json`, e.g. `{"MRI": "Em Are Eye"}`. Letter by letter, write the letter names, with A as "Eigh": a bare "A" is read as "uh" and "Ay" as the letter I. A hard g is "gh".
- With the Kokoro voice, `check_phonemes.py <project>` prints how each entry will be spoken.
- No parentheses, slashes or symbols in narration that you would not say aloud.
- Kokoro `af_sarah` reads plain prose at about 165 words per minute. Mac voices vary. Plan about 140 to 150 spoken words per minute of video once pauses are added (0.45 s after each sentence, 1 s after each scene).

## Optional header sections

Above the first scene you can put anything: title, sources, assumptions, a timing table, open questions. Keep an "Assumptions" list so the user can see choices they did not make.

## pronunciations.json (optional, in the project folder)

```json
{"MRI": "Em Are Eye", "Nguyen": "Win"}
```

Whole-word, case-sensitive replacement applied only to the text sent to the voice (Kokoro or `say`).

## Kokoro voice tips

Tested with `kokoro-onnx` 0.6.1 (it phonemizes with eSpeak NG, not the `misaki` library the Hugging Face demo uses):

- **Intonation comes from punctuation.** `; : , . ! ? - ...` and quotes pass through to the model unchanged. A comma adds a short pause and a lift, a colon or semicolon a longer break, a question mark a rising ending. To change how a sentence is delivered, change its punctuation (split a long sentence, add a comma before the key phrase) rather than the words.
- **Do not use the demo's markdown syntax.** `[word](/phonemes/)` and `[word](-1)` or `[word](+2)` (custom phonemes, lower or raise stress) are features of `misaki`, which this skill does not use. Here the brackets and slashes are read aloud.
- **Fix a name by respelling** in `pronunciations.json`, as for `say`: hyphenated syllables work ("Die-morfoss"). Capitalize the stressed syllable if the first try is wrong. Always listen to the result.
- Exact phonemes are possible only by changing `kokoro_say.py` to phonemize with eSpeak and pass `is_phonemes=True` to `Kokoro.create` for that sentence (the token set is the same IPA-style set as the demo). This is not built.

## Timing output

`build_audio.py` writes `timing.json`:

```json
{"1": {"title": "...", "duration": 13.6, "starts": [0.0, 3.56, 9.97], "sentences": ["...", "...", "..."]}}
```

`starts[k]` is when sentence k begins in the scene's audio. `duration` includes the 1 s silent tail.

## Chapter markers (optional)

After the final build, this adds one chapter per scene to the video, for players that show chapters:

```bash
python3 <skill dir>/scripts/add_chapters.py <project>
```

- Chapter titles are the scene headings without "Scene N:", so write headings a viewer can understand.
- It also writes `<project>/chapters.txt` with lines like `0:42 Timing the orbit`, to paste into a video description.
- The video in `out/` is replaced without re-encoding. `--keep` also keeps the original, and `--out other.mp4` leaves it alone. If `out/` holds more than one video, give the path after the project folder.
- Run it again after every rebuild, because a new build has no chapters.
