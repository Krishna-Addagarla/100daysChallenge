# How to write a day

The portal is a study guide, not a textbook. It tells the reader exactly what to cover today, where to
learn it, and how to know they are done. The linked page does the teaching.

**The reader is a beginner who meets every topic for the first time.** They want to pass interviews at
companies such as Google and Netflix. So explain simply, but do not leave the hard parts out.

Day 1 of each track shows the parts. **Days written from 2 January 2027 on use the short form below.** Earlier days may
keep their longer text: the page shows a to-do list and keeps explanations closed under "Help".

## The short form

The page is a to-do list. Every word must help the reader to do the task.

| Part | Limit |
|---|---|
| First line of a topic or exercise | 1 sentence, at most 25 words, with a tiny example if it helps |
| `Word:` lines | 0 to 2 per topic |
| Points to cover | 2 to 4, at most 15 words each |
| Steps of an exercise | 3 to 6, at most 25 words each |
| A whole topic | 50 to 110 words |
| Text under a pattern | 2 to 4 sentences. A table only if the code is hard to follow |
| Hint, `Asks:` | at most 30 words each |
| Answer to a Prove question | 2 or 3 sentences, at most 55 words |
| A whole day | at most 850 words |

A topic in the short form:

```
- **Union by size** — Hang the smaller group under the larger one, so the paths to the leader stay short.
  Word: leader — the one member that stands for the whole group
  - Why hanging a big group under a small one makes long chains
  - What path compression does during `find`
  - The cost of both together: almost `O(1)` per call
  Learn: [Disjoint Set Union (CP-Algorithms)](https://cp-algorithms.com/data_structures/disjoint_set_union.html) — read "Union by size / rank"
  Done: you can draw the groups after joining 1-2, 3-4 and 2-4, and name the leader.
```

## The parts of a day

```
### Learn
- **Title** — What it is, in 1 to 3 plain sentences (at most 60 words), with a small example or comparison.
  Word: term — what it means, in one line
  - A point to cover
  - Another point
  Learn: [Page or video title (site)](https://...) — which part to read or watch
  Done: you can ... (something the reader can test on themselves)

### Pattern            (DSA only; the code, then an explanation outside the code block)
**The idea:** one or two sentences. Then a small table or list that follows the code on a tiny input.

### Solve              (DSA only)
- 217 — The hint: how to start, without giving the full solution.
  Asks: what the problem asks, in your own plain words, with one tiny example.

### Build
- **Title** — What you make, and why it is worth making.
  1. A step
  2. Another step
  Done: ... (a result the reader can check)

### Prove
- Q: The question
  A: The answer, in plain words, 2 to 5 sentences.

### Read               (optional extras, 1 to 3 links)
- [Title](https://...) — what it is good for
```

## Rules

**Words**
- Explain every new term, abbreviation and symbol at first use: in the first line, or as a `Word:` line.
  Use 1 to 3 `Word:` lines per topic, and none if nothing is new. Do not explain a word again on a later day.
- Use short sentences and everyday words. Spell things out: no arrows, no "w/", no strings of noun after noun.
- Use small real numbers in examples, and check them by calculating them.
- A whole topic has 50 to 110 words (older days: up to 170).

**Points to cover**
- 2 to 5 per topic. Each names something exact ("why `pop(0)` is slow"), never a vague area ("lists").
- Say what to find out, and give the key fact when it is short.

**Links**
- One link per topic, to the best free page for a beginner. Good official docs, university notes, known
  engineering blogs and known teachers are welcome. No paid courses, and no pages behind a login.
- Open every page before you use it, and check that it really covers the points. Name the exact section.
- Never invent a section name, a title or a time in a video. Do not give minutes unless you know them.
- A task that takes a fixed time starts with it: "35 minutes: ...". The page shows that time, and the other tasks
  share the rest of the day. At least 3 minutes must remain for each of them.
- The part to read should take about 5 to 15 minutes. If a page is long, name the one or two sections.
- If no page covers a point, explain that point on the page in a sentence.

**Exercises**
- 3 to 7 steps, in order, that a beginner can follow. Give the command or the function name where it helps.
- Keep every requirement that proves the work is right.

**Do not change**
- Titles, Prove questions, LeetCode numbers, `Goal:` meaning, `Time:` values, and the order of items.
  Ticks are saved under the titles and questions.
